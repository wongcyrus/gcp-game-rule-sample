"""Check phase: verify log-based counter metric filter and Cloud Monitoring time-series updates."""
import re
import time

from google.api import metric_pb2
from google.cloud import logging as cloud_logging
from google.cloud import monitoring_v3
from google.cloud.logging_v2.services.metrics_service_v2 import MetricsServiceV2Client

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    metric_name = json_input["metric_name"]
    log_name = json_input["log_name"]
    creds = json_input.get("credentials")

    metrics_client = MetricsServiceV2Client(credentials=creds)
    metric_resource_name = f"projects/{project_id}/metrics/{metric_name}"

    def _verify_metric_config():
        metric = metrics_client.get_log_metric(request={"metric_name": metric_resource_name})
        assert (
            metric.metric_descriptor.metric_kind
            == metric_pb2.MetricDescriptor.MetricKind.DELTA
        ), (
            f"Expected metric {metric_name!r} to have metric_kind DELTA, "
            f"got {metric.metric_descriptor.metric_kind}"
        )
        assert (
            metric.metric_descriptor.value_type
            == metric_pb2.MetricDescriptor.ValueType.INT64
        ), (
            f"Expected metric {metric_name!r} to have value_type INT64, "
            f"got {metric.metric_descriptor.value_type}"
        )
        assert log_name in metric.filter, (
            f"Expected metric {metric_name!r} filter to scope to log {log_name!r}, "
            f"got filter={metric.filter!r}"
        )
        assert re.search(r'severity\s*(?:=|>=|:)\s*"?ERROR"?', metric.filter), (
            f"Expected metric {metric_name!r} filter to match ERROR severity logs "
            f"(e.g. severity=\"ERROR\" or severity>=ERROR), got filter={metric.filter!r}"
        )
        assert not re.search(
            r'severity\s*(?:=|>=|:)\s*"?(?:DEBUG|INFO|NOTICE|WARNING)"?',
            metric.filter,
        ), (
            f"Metric {metric_name!r} filter still targets non-ERROR severity "
            f"(DEBUG/INFO/NOTICE/WARNING): filter={metric.filter!r}"
        )

    retry_on_gcp_propagation(_verify_metric_config)

    logging_client = cloud_logging.Client(project=project_id, credentials=creds)
    logger = logging_client.logger(log_name)
    monitoring_client = monitoring_v3.MetricServiceClient(credentials=creds)
    project_name = f"projects/{project_id}"
    metric_type = f"logging.googleapis.com/user/{metric_name}"

    def _verify_metric_timeseries():
        now_seconds = int(time.time())
        interval = monitoring_v3.TimeInterval(
            {
                "end_time": {"seconds": now_seconds, "nanos": 0},
                "start_time": {"seconds": now_seconds - 900, "nanos": 0},
            }
        )
        series_list = list(
            monitoring_client.list_time_series(
                request={
                    "name": project_name,
                    "filter": f'metric.type = "{metric_type}"',
                    "interval": interval,
                    "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL,
                }
            )
        )
        total_count = sum(
            point.value.int64_value
            for series in series_list
            for point in series.points
        )
        if total_count < 1:
            # Emit a fresh ERROR log entry so that once Cloud Logging finishes
            # propagating the updated metric filter to its ingestion pipeline,
            # a matching log is evaluated and flushed to Cloud Monitoring.
            logger.log_struct(
                {
                    "service": "orders-api",
                    "status": "error",
                    "error_code": "DB_CONN_TIMEOUT",
                    "message": "Probe application error log for metric verification",
                },
                severity="ERROR",
            )
        assert total_count >= 1, (
            f"Expected Cloud Monitoring time series for {metric_type!r} to record "
            f"at least 1 error log increment, got total_count={total_count} "
            f"(series_count={len(series_list)})"
        )

    retry_on_gcp_propagation(
        _verify_metric_timeseries,
        max_attempts=20,
        initial_delay=10.0,
        backoff=1.2,
        max_delay=15.0,
        retry_assertions=True,
    )

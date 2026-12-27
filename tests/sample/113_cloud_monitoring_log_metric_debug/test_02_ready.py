"""Ready phase: verify pre-created Cloud Logging log-based metric is provisioned."""
from google.api import metric_pb2
from google.cloud.logging_v2.services.metrics_service_v2 import MetricsServiceV2Client

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    metric_name = json_input["metric_name"]
    log_name = json_input["log_name"]
    creds = json_input.get("credentials")

    metrics_client = MetricsServiceV2Client(credentials=creds)
    metric_resource_name = f"projects/{project_id}/metrics/{metric_name}"
    metric = metrics_client.get_log_metric(request={"metric_name": metric_resource_name})

    assert metric.name == metric_name, (
        f"Expected log-based metric {metric_name!r}, got {metric.name!r}"
    )
    assert log_name in metric.filter, (
        f"Expected initial metric filter to reference log {log_name!r}, "
        f"got {metric.filter!r}"
    )
    assert (
        metric.metric_descriptor.metric_kind == metric_pb2.MetricDescriptor.MetricKind.DELTA
    ), (
        f"Expected DELTA counter metric kind, got {metric.metric_descriptor.metric_kind}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

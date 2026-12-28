"""Check phase: verify Cloud Run ingress/IAM, Cloud Tasks queue config, and live delivery."""
from google.cloud import run_v2
from google.cloud import tasks_v2

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    queue_name = json_input["queue_name"]
    service_name = json_input["service_name"]
    sa_id = json_input["sa_id"]
    creds = json_input.get("credentials")

    expected_sa_email = f"{sa_id}@{project_id}.iam.gserviceaccount.com"

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    tasks_client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = tasks_client.queue_path(project_id, gcp_region, queue_name)

    def _verify_routing_and_delivery():
        service = run_client.get_service(request={"name": service_path})
        assert service.uri and service.uri.startswith("https://"), (
            f"Expected Cloud Run service {service_name} to have an HTTPS URI, "
            f"got {service.uri!r}"
        )
        assert (
            service.terminal_condition.state
            == run_v2.Condition.State.CONDITION_SUCCEEDED
        ), (
            f"Expected Cloud Run service {service_name} to be READY, "
            f"got {service.terminal_condition.state}"
        )
        assert service.ingress == run_v2.IngressTraffic.INGRESS_TRAFFIC_ALL, (
            f"Expected Cloud Run service {service_name} ingress to be INGRESS_TRAFFIC_ALL, "
            f"got {service.ingress}"
        )

        policy = run_client.get_iam_policy(request={"resource": service_path})
        has_invoker = any(
            binding.role == "roles/run.invoker"
            and f"serviceAccount:{expected_sa_email}" in binding.members
            for binding in policy.bindings
        )
        assert has_invoker, (
            f"Expected {expected_sa_email} to hold roles/run.invoker on {service_name}"
        )

        queue = tasks_client.get_queue(request={"name": queue_path})
        assert queue.state == tasks_v2.Queue.State.RUNNING, (
            f"Expected queue {queue_name} to be RUNNING, got {queue.state}"
        )

        rate_limits = queue.rate_limits
        assert rate_limits is not None, "Expected queue rate_limits to be configured"
        assert rate_limits.max_dispatches_per_second == 10.0, (
            f"Expected max_dispatches_per_second=10.0, "
            f"got {rate_limits.max_dispatches_per_second}"
        )
        assert rate_limits.max_concurrent_dispatches == 5, (
            f"Expected max_concurrent_dispatches=5, "
            f"got {rate_limits.max_concurrent_dispatches}"
        )

        retry_config = queue.retry_config
        assert retry_config is not None, "Expected queue retry_config to be configured"
        assert retry_config.max_attempts == 10, (
            f"Expected retry_config.max_attempts=10, got {retry_config.max_attempts}"
        )
        assert retry_config.min_backoff.seconds == 5, (
            f"Expected retry_config.min_backoff=5s, got {retry_config.min_backoff.seconds}s"
        )
        assert retry_config.max_backoff.seconds == 60, (
            f"Expected retry_config.max_backoff=60s, got {retry_config.max_backoff.seconds}s"
        )
        assert retry_config.max_doublings == 3, (
            f"Expected retry_config.max_doublings=3, got {retry_config.max_doublings}"
        )

        logging_config = queue.stackdriver_logging_config
        assert logging_config is not None, (
            "Expected stackdriver_logging_config to be configured"
        )
        assert logging_config.sampling_ratio == 1.0, (
            f"Expected stackdriver_logging_config.sampling_ratio=1.0, "
            f"got {logging_config.sampling_ratio}"
        )

        remaining_tasks = list(tasks_client.list_tasks(request={"parent": queue_path}))
        assert len(remaining_tasks) == 0, (
            f"Expected queued probe task to be dispatched and drained, "
            f"but found {len(remaining_tasks)} pending/retrying task(s)"
        )

    retry_on_gcp_propagation(_verify_routing_and_delivery, retry_assertions=True)

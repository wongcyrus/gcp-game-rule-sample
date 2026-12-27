"""Check phase: verify Cloud Tasks queue existence, state, rate limits, and retry config."""
from google.cloud import tasks_v2

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _duration_seconds(duration) -> float:
    if duration is None:
        return 0.0
    if hasattr(duration, "total_seconds"):
        return float(duration.total_seconds())
    seconds = getattr(duration, "seconds", 0) or 0
    nanos = getattr(duration, "nanos", 0) or 0
    return float(seconds) + float(nanos) / 1e9


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    queue_name = json_input["queue_name"]
    creds = json_input.get("credentials")

    client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = client.queue_path(project_id, gcp_region, queue_name)

    def _verify_queue():
        queue = client.get_queue(request={"name": queue_path})
        assert queue.state == tasks_v2.Queue.State.RUNNING, (
            f"Expected queue {queue_name} to be RUNNING, got {queue.state}"
        )

        rate_limits = queue.rate_limits
        assert abs(rate_limits.max_dispatches_per_second - 5.0) < 1e-6, (
            f"Expected max_dispatches_per_second=5, "
            f"got {rate_limits.max_dispatches_per_second}"
        )
        assert rate_limits.max_concurrent_dispatches == 2, (
            f"Expected max_concurrent_dispatches=2, "
            f"got {rate_limits.max_concurrent_dispatches}"
        )

        retry_config = queue.retry_config
        assert retry_config.max_attempts == 5, (
            f"Expected max_attempts=5, got {retry_config.max_attempts}"
        )
        min_backoff_sec = _duration_seconds(retry_config.min_backoff)
        assert abs(min_backoff_sec - 2.0) < 1e-6, (
            f"Expected min_backoff=2s, got {min_backoff_sec}s"
        )
        max_backoff_sec = _duration_seconds(retry_config.max_backoff)
        assert abs(max_backoff_sec - 60.0) < 1e-6, (
            f"Expected max_backoff=60s, got {max_backoff_sec}s"
        )
        assert retry_config.max_doublings == 3, (
            f"Expected max_doublings=3, got {retry_config.max_doublings}"
        )

    retry_on_gcp_propagation(_verify_queue, retry_assertions=True)

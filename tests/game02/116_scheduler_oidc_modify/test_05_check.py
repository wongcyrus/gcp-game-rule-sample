"""Check phase: verify Cloud Scheduler job schedule, timezone, retry policy, and OIDC auth."""
from google.cloud import run_v2, scheduler_v1

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _duration_seconds(val) -> int:
    if val is None:
        return 0
    if hasattr(val, "total_seconds"):
        return int(val.total_seconds())
    return int(getattr(val, "seconds", 0))


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    job_name = json_input["job_name"]
    service_name = json_input["service_name"]
    service_account_id = json_input["service_account_id"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    sched_client = scheduler_v1.CloudSchedulerClient(credentials=creds)

    service_path = run_client.service_path(project_id, gcp_region, service_name)
    job_path = sched_client.job_path(project_id, gcp_region, job_name)
    expected_sa_email = f"{service_account_id}@{project_id}.iam.gserviceaccount.com"

    def _verify_scheduler_job():
        service = run_client.get_service(name=service_path)
        job = sched_client.get_job(name=job_path)

        assert job.state == scheduler_v1.Job.State.ENABLED, (
            f"Expected Cloud Scheduler job {job_name} to be ENABLED, got {job.state!r}"
        )
        assert job.schedule == "*/15 * * * *", (
            f"Expected schedule '*/15 * * * *' on {job_name}, got {job.schedule!r}"
        )
        assert job.time_zone == "America/New_York", (
            f"Expected time_zone 'America/New_York' on {job_name}, got {job.time_zone!r}"
        )

        retry_cfg = job.retry_config
        assert retry_cfg is not None, f"Expected retry_config on job {job_name}"
        assert retry_cfg.retry_count == 3, (
            f"Expected retry_count=3 on {job_name}, got {retry_cfg.retry_count}"
        )
        assert _duration_seconds(retry_cfg.max_retry_duration) == 600, (
            f"Expected max_retry_duration=600s on {job_name}, "
            f"got {_duration_seconds(retry_cfg.max_retry_duration)}s"
        )
        assert _duration_seconds(retry_cfg.min_backoff_duration) == 10, (
            f"Expected min_backoff_duration=10s on {job_name}, "
            f"got {_duration_seconds(retry_cfg.min_backoff_duration)}s"
        )
        assert _duration_seconds(retry_cfg.max_backoff_duration) == 300, (
            f"Expected max_backoff_duration=300s on {job_name}, "
            f"got {_duration_seconds(retry_cfg.max_backoff_duration)}s"
        )
        assert retry_cfg.max_doublings == 3, (
            f"Expected max_doublings=3 on {job_name}, got {retry_cfg.max_doublings}"
        )

        http_target = job.http_target
        assert http_target is not None, f"Expected http_target on job {job_name}"
        assert http_target.http_method == scheduler_v1.HttpMethod.POST, (
            f"Expected http_method=POST on {job_name}, got {http_target.http_method!r}"
        )
        assert http_target.uri.rstrip("/") == service.uri.rstrip("/"), (
            f"Expected http_target.uri to target {service.uri!r}, got {http_target.uri!r}"
        )

        oidc = http_target.oidc_token
        assert oidc is not None, f"Expected oidc_token configured on job {job_name}"
        assert oidc.service_account_email == expected_sa_email, (
            f"Expected OIDC service_account_email {expected_sa_email!r}, "
            f"got {oidc.service_account_email!r}"
        )
        assert oidc.audience.rstrip("/") in ("", service.uri.rstrip("/")), (
            f"Expected OIDC audience to match {service.uri!r}, got {oidc.audience!r}"
        )

    retry_on_gcp_propagation(_verify_scheduler_job, retry_assertions=True)

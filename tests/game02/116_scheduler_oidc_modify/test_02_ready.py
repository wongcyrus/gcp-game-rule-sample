"""Ready phase: verify pre-created Cloud Scheduler job and Cloud Run target exist."""
from google.cloud import run_v2, scheduler_v1

from helper.gcp_tf_helper import wait_setup_ready


def _check_setup_ready(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    job_name = json_input["job_name"]
    service_name = json_input["service_name"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    service = run_client.get_service(name=service_path)
    assert service.uri, f"Expected Cloud Run service {service_name} to have a URI"

    sched_client = scheduler_v1.CloudSchedulerClient(credentials=creds)
    job_path = sched_client.job_path(project_id, gcp_region, job_name)
    job = sched_client.get_job(name=job_path)

    assert job.http_target is not None, f"Expected HTTP target on job {job_name}"
    assert job.http_target.oidc_token is not None, (
        f"Expected initial OIDC token configuration on job {job_name}"
    )
    return True


def test_ready(json_input):
    assert wait_setup_ready(json_input, _check_setup_ready, timeout_seconds=120) is True

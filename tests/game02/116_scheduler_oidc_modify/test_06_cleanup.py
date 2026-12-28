"""Cleanup phase: idempotent 3-stage Terraform-first cleanup."""
from google.api_core.exceptions import NotFound
from google.cloud import run_v2, scheduler_v1

from helper.gcp_tf_helper import destroy_task_infra


def test_cleanup(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    job_name = json_input["job_name"]
    service_name = json_input["service_name"]
    creds = json_input.get("credentials")

    sched_client = scheduler_v1.CloudSchedulerClient(credentials=creds)
    run_client = run_v2.ServicesClient(credentials=creds)

    job_path = sched_client.job_path(project_id, gcp_region, job_name)
    service_path = run_client.service_path(project_id, gcp_region, service_name)

    # Stage 1: Pre-destroy — pause scheduler job so no new triggers fire during teardown.
    try:
        sched_client.pause_job(name=job_path)
    except NotFound:
        pass

    # Stage 2: Primary Terraform-managed infrastructure teardown.
    destroy_task_infra(json_input)

    # Stage 3: Post-destroy SDK cleanup — idempotently remove any remaining resources.
    try:
        sched_client.delete_job(name=job_path)
    except NotFound:
        pass

    try:
        run_client.delete_service(name=service_path).result()
    except NotFound:
        pass

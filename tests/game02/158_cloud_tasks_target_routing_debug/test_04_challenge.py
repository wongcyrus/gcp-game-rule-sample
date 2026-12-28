"""Challenge phase: enqueue an OIDC-authenticated HTTP task targeting Cloud Run."""
from google.cloud import run_v2
from google.cloud import tasks_v2

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_challenge(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    queue_name = json_input["queue_name"]
    service_name = json_input["service_name"]
    sa_id = json_input["sa_id"]
    creds = json_input.get("credentials")

    run_client = run_v2.ServicesClient(credentials=creds)
    service_path = run_client.service_path(project_id, gcp_region, service_name)
    service = run_client.get_service(request={"name": service_path})
    target_uri = service.uri.rstrip("/")
    expected_sa_email = f"{sa_id}@{project_id}.iam.gserviceaccount.com"

    tasks_client = tasks_v2.CloudTasksClient(credentials=creds)
    queue_path = tasks_client.queue_path(project_id, gcp_region, queue_name)

    task = tasks_v2.Task(
        http_request=tasks_v2.HttpRequest(
            http_method=tasks_v2.HttpMethod.POST,
            url=f"{target_uri}/dispatch",
            body=b'{"event":"target-routing-probe"}',
            oidc_token=tasks_v2.OidcToken(
                service_account_email=expected_sa_email,
                audience=target_uri,
            ),
        )
    )

    created_task = retry_on_gcp_propagation(
        lambda: tasks_client.create_task(request={"parent": queue_path, "task": task})
    )
    assert created_task.name, "Failed to enqueue probe task into Cloud Tasks queue"

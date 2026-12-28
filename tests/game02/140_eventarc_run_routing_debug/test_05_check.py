"""Check phase: verify Eventarc event filter, destination path, IAM, and live Cloud Run event delivery."""
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from google.auth.transport.requests import AuthorizedSession
from google.cloud import eventarc_v1, run_v2, storage

from helper.gcp_tf_helper import retry_on_gcp_propagation

VERIFY_PROBE_BLOB_NAME = "eventarc-verify-probe.txt"


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    trigger_name = json_input["trigger_name"]
    service_name = json_input["service_name"]
    bucket_name = json_input["bucket_name"]
    service_account_id = json_input["service_account_id"]
    creds = json_input.get("credentials")

    expected_sa_email = f"{service_account_id}@{project_id}.iam.gserviceaccount.com"
    expected_member = f"serviceAccount:{expected_sa_email}"

    eventarc_client = eventarc_v1.EventarcClient(credentials=creds)
    run_client = run_v2.ServicesClient(credentials=creds)
    storage_client = storage.Client(project=project_id, credentials=creds)

    trigger_path = eventarc_client.trigger_path(project_id, gcp_region, trigger_name)
    service_path = run_client.service_path(project_id, gcp_region, service_name)

    def _verify_trigger_and_cloud_run():
        trigger = eventarc_client.get_trigger(request={"name": trigger_path})
        filters = {flt.attribute: flt.value for flt in trigger.event_filters}

        assert filters.get("type") == "google.cloud.storage.object.v1.finalized", (
            f"Expected Eventarc trigger {trigger_name} 'type' filter to be "
            f"'google.cloud.storage.object.v1.finalized', got {filters.get('type')!r}"
        )
        assert filters.get("bucket") == bucket_name, (
            f"Expected Eventarc trigger {trigger_name} 'bucket' filter to be "
            f"{bucket_name!r}, got {filters.get('bucket')!r}"
        )

        cloud_run_dest = trigger.destination.cloud_run
        assert cloud_run_dest and cloud_run_dest.service, (
            f"Expected Eventarc trigger {trigger_name} to target a Cloud Run destination"
        )
        assert (
            cloud_run_dest.service == service_name
            or cloud_run_dest.service.endswith(f"/services/{service_name}")
        ), (
            f"Expected Eventarc trigger {trigger_name} destination service "
            f"{service_name!r}, got {cloud_run_dest.service!r}"
        )
        assert cloud_run_dest.region == gcp_region, (
            f"Expected Eventarc trigger {trigger_name} destination region "
            f"{gcp_region!r}, got {cloud_run_dest.region!r}"
        )
        assert cloud_run_dest.path == "/events", (
            f"Expected Eventarc trigger {trigger_name} Cloud Run destination path "
            f"'/events', got {cloud_run_dest.path!r}"
        )
        assert trigger.service_account == expected_sa_email, (
            f"Expected Eventarc trigger {trigger_name} service account "
            f"{expected_sa_email!r}, got {trigger.service_account!r}"
        )
        assert not trigger.conditions, (
            f"Expected Eventarc trigger {trigger_name} to have no error conditions, "
            f"got {dict(trigger.conditions)!r}"
        )

        service = run_client.get_service(request={"name": service_path})
        assert (
            service.terminal_condition.state
            == run_v2.Condition.State.CONDITION_SUCCEEDED
        ), (
            f"Expected Cloud Run service {service_name} to be healthy, "
            f"got state={service.terminal_condition.state}"
        )
        assert service.latest_ready_revision, (
            f"Expected Cloud Run service {service_name} to have a ready revision"
        )

        policy = run_client.get_iam_policy(request={"resource": service_path})
        bound_roles = {
            binding.role
            for binding in policy.bindings
            if expected_member in binding.members
        }
        assert "roles/run.invoker" in bound_roles, (
            f"Expected {expected_sa_email} to hold 'roles/run.invoker' on Cloud Run "
            f"service {service_name}, found roles={sorted(bound_roles)!r}"
        )

    retry_on_gcp_propagation(_verify_trigger_and_cloud_run, retry_assertions=True)

    # Emit a fresh object.v1.finalized event and re-emit periodically if needed
    # while new GCS bucket notification / Eventarc routing finishes propagating.
    since = (datetime.now(timezone.utc) - timedelta(minutes=15)).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )
    bucket = storage_client.bucket(bucket_name)
    verify_blob = bucket.blob(VERIFY_PROBE_BLOB_NAME)
    verify_blob.upload_from_string(
        "eventarc-routing-verify-probe",
        content_type="text/plain",
    )

    if creds is not None:
        session = AuthorizedSession(creds)
        log_filter = (
            f'resource.type="cloud_run_revision" '
            f'resource.labels.service_name="{service_name}" '
            f'resource.labels.location="{gcp_region}" '
            f'httpRequest.requestMethod="POST" '
            f'httpRequest.status=200 '
            f'timestamp>="{since}"'
        )
        attempt_counter = {"count": 0}

        def _verify_routed_event_delivery():
            attempt_counter["count"] += 1
            if attempt_counter["count"] > 1 and attempt_counter["count"] % 3 == 1:
                verify_blob.upload_from_string(
                    f"eventarc-routing-verify-probe-{attempt_counter['count']}",
                    content_type="text/plain",
                )

            resp = session.post(
                "https://logging.googleapis.com/v2/entries:list",
                json={
                    "resourceNames": [f"projects/{project_id}"],
                    "filter": log_filter,
                    "orderBy": "timestamp desc",
                    "pageSize": 20,
                },
                timeout=30,
            )
            resp.raise_for_status()
            entries = resp.json().get("entries", [])
            matched = [
                entry
                for entry in entries
                if urlparse(entry.get("httpRequest", {}).get("requestUrl", "")).path
                == "/events"
            ]
            assert matched, (
                f"Expected Cloud Run service {service_name} to record at least one "
                f"HTTP 200 POST request at '/events' from Eventarc trigger {trigger_name}"
            )

        retry_on_gcp_propagation(
            _verify_routed_event_delivery,
            max_attempts=14,
            initial_delay=5.0,
            backoff=1.2,
            max_delay=10.0,
            retry_assertions=True,
        )

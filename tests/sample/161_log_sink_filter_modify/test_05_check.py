"""Check phase: verify Log Router sink filter restricts routing to WARNING+ logs."""
import re

from google.api_core.exceptions import NotFound
from google.cloud import storage
from google.cloud.logging_v2.services.config_service_v2 import ConfigServiceV2Client

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    bucket_name = json_input["bucket_name"]
    sink_name = json_input["sink_name"]
    creds = json_input.get("credentials")

    storage_client = storage.Client(project=project_id, credentials=creds)
    logging_client = ConfigServiceV2Client(credentials=creds)

    def _verify_sink():
        try:
            bucket = storage_client.get_bucket(bucket_name)
        except NotFound as exc:
            raise AssertionError(
                f"Expected destination Cloud Storage bucket '{bucket_name}' in project '{project_id}'."
            ) from exc

        sink_path = f"projects/{project_id}/sinks/{sink_name}"
        try:
            sink = logging_client.get_sink(request={"sink_name": sink_path})
        except NotFound as exc:
            raise AssertionError(
                f"Expected Cloud Logging sink '{sink_name}' in project '{project_id}', "
                "but it was not found."
            ) from exc

        assert not sink.disabled, (
            f"Expected sink '{sink_name}' to be enabled (disabled=false), "
            f"got disabled={sink.disabled}"
        )

        expected_destination = f"storage.googleapis.com/{bucket_name}"
        assert sink.destination == expected_destination, (
            f"Expected sink '{sink_name}' destination '{expected_destination}', "
            f"got '{sink.destination}'"
        )

        writer_identity = (sink.writer_identity or "").strip()
        assert writer_identity, (
            f"Expected sink '{sink_name}' to have a unique writer_identity configured."
        )

        policy = bucket.get_iam_policy(requested_policy_version=3)
        writer_roles = {
            binding["role"]
            for binding in policy.bindings
            if writer_identity in binding.get("members", set())
        }
        allowed_roles = {
            "roles/storage.objectCreator",
            "roles/storage.objectAdmin",
            "roles/storage.admin",
        }
        assert writer_roles & allowed_roles, (
            f"Expected writer identity '{writer_identity}' to have write permission "
            f"({sorted(allowed_roles)}) on bucket '{bucket_name}', found roles: {sorted(writer_roles)}"
        )

        raw_filter = (sink.filter or "").strip()
        normalized_filter = re.sub(r"\s+", " ", raw_filter)
        assert normalized_filter, (
            f"Expected sink '{sink_name}' to define a non-empty inclusion filter."
        )

        assert re.search(
            r"\bseverity\s*(>=\s*WARNING|>\s*NOTICE)\b", normalized_filter
        ), (
            f"Expected sink filter to restrict routing to WARNING and higher severities "
            f"(e.g., 'severity >= WARNING'), got: {raw_filter}"
        )

        assert not re.search(
            r"\bseverity\s*(>=\s*(ERROR|CRITICAL|ALERT|EMERGENCY)|>\s*WARNING|=\s*WARNING)\b",
            normalized_filter,
        ), (
            f"Sink filter must include both WARNING and higher-severity events (ERROR+), "
            f"got: {raw_filter}"
        )

        assert not re.search(
            r"\bseverity\s*(>=\s*(DEFAULT|DEBUG|INFO|NOTICE)|<=\s*|<\s*)",
            normalized_filter,
        ), (
            f"Sink filter must exclude INFO and lower-severity logs and use an inclusion "
            f"filter (severity >= WARNING), got: {raw_filter}"
        )

    retry_on_gcp_propagation(_verify_sink, retry_assertions=True)

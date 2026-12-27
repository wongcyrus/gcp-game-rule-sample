"""Check phase: verify Cloud Logging exclusion rule exists, is enabled, and filters correctly."""
import re

from google.api_core.exceptions import NotFound
from google.cloud.logging_v2.services.config_service_v2 import ConfigServiceV2Client

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _find_exclusion(client: ConfigServiceV2Client, project_id: str, exclusion_name: str):
    exclusion_path = f"projects/{project_id}/exclusions/{exclusion_name}"
    try:
        return client.get_exclusion(request={"name": exclusion_path})
    except NotFound:
        pass

    # Also support Console-created exclusions added to the _Default sink.
    try:
        default_sink = client.get_sink(
            request={"sink_name": f"projects/{project_id}/sinks/_Default"}
        )
        for exc in getattr(default_sink, "exclusions", []) or []:
            if exc.name == exclusion_name:
                return exc
    except NotFound:
        pass

    return None


def test_check(json_input):
    project_id = json_input["project_id"]
    exclusion_name = json_input["exclusion_name"]
    creds = json_input.get("credentials")

    client = ConfigServiceV2Client(credentials=creds)

    def _verify_exclusion():
        exclusion = _find_exclusion(client, project_id, exclusion_name)
        assert exclusion is not None, (
            f"Expected Cloud Logging exclusion '{exclusion_name}' in project '{project_id}', "
            "but it was not found."
        )
        assert not exclusion.disabled, (
            f"Expected exclusion '{exclusion_name}' to be enabled (disabled=false), "
            f"got disabled={exclusion.disabled}"
        )

        raw_filter = (exclusion.filter or "").strip()
        normalized_filter = re.sub(r"\s+", " ", raw_filter)
        assert normalized_filter, (
            f"Expected exclusion '{exclusion_name}' to define a non-empty filter."
        )

        assert re.search(r"httpRequest\.status\s*=\s*200\b", normalized_filter), (
            f"Expected filter to match HTTP 200 requests (httpRequest.status = 200), "
            f"got: {raw_filter}"
        )
        assert re.search(r'httpRequest\.requestUrl\s*[:=]\s*"/healthz"', normalized_filter), (
            f'Expected filter to match health check path "/healthz" '
            f'(httpRequest.requestUrl : "/healthz"), got: {raw_filter}'
        )
        assert re.search(r"\bOR\b", normalized_filter), (
            f"Expected filter to combine health check and severity conditions with OR, "
            f"got: {raw_filter}"
        )
        assert re.search(
            r"severity\s*(<\s*WARNING|<=\s*(NOTICE|INFO))", normalized_filter
        ), (
            f"Expected filter to suppress low-severity logs (severity < WARNING), "
            f"got: {raw_filter}"
        )
        assert not re.search(
            r"severity\s*(>=?|<=?|=)\s*(ERROR|CRITICAL|ALERT|EMERGENCY)",
            normalized_filter,
        ), (
            f"Filter must retain ERROR and higher-severity telemetry, got: {raw_filter}"
        )
        assert not re.search(r"severity\s*>=\s*WARNING", normalized_filter), (
            f"Filter must retain WARNING and higher-severity telemetry, got: {raw_filter}"
        )

    retry_on_gcp_propagation(_verify_exclusion, retry_assertions=True)

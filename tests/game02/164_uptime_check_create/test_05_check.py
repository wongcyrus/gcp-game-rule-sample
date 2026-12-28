"""Check phase: verify Cloud Monitoring synthetic HTTP uptime check configuration."""
from google.cloud import monitoring_v3

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _duration_seconds(dur) -> float:
    if hasattr(dur, "total_seconds"):
        return dur.total_seconds()
    return float(getattr(dur, "seconds", 0))


def test_check(json_input):
    project_id = json_input["project_id"]
    uptime_check_name = json_input["uptime_check_name"]
    creds = json_input.get("credentials")

    client = monitoring_v3.UptimeCheckServiceClient(credentials=creds)
    parent = f"projects/{project_id}"

    RequestMethod = monitoring_v3.UptimeCheckConfig.HttpCheck.RequestMethod
    ContentMatcherOption = (
        monitoring_v3.UptimeCheckConfig.ContentMatcher.ContentMatcherOption
    )
    StatusClass = (
        monitoring_v3.UptimeCheckConfig.HttpCheck.ResponseStatusCode.StatusClass
    )

    def _verify_uptime_check():
        matching = [
            cfg
            for cfg in client.list_uptime_check_configs(request={"parent": parent})
            if cfg.display_name == uptime_check_name
        ]
        assert len(matching) == 1, (
            f"Expected exactly 1 uptime check named {uptime_check_name!r} in "
            f"{project_id}, found {len(matching)}"
        )
        cfg = matching[0]

        assert _duration_seconds(cfg.period) == 60, (
            f"Expected polling period of 60 seconds (1 minute), "
            f"got {_duration_seconds(cfg.period)}s"
        )
        assert _duration_seconds(cfg.timeout) == 10, (
            f"Expected response timeout of 10 seconds, "
            f"got {_duration_seconds(cfg.timeout)}s"
        )

        mr = cfg.monitored_resource
        assert mr.type == "uptime_url", (
            f"Expected monitored_resource.type 'uptime_url', got {mr.type!r}"
        )
        assert mr.labels.get("host") == "example.com", (
            f"Expected monitored_resource host 'example.com', "
            f"got {mr.labels.get('host')!r}"
        )
        assert mr.labels.get("project_id") == project_id, (
            f"Expected monitored_resource project_id {project_id!r}, "
            f"got {mr.labels.get('project_id')!r}"
        )

        hc = cfg.http_check
        assert hc.use_ssl is True, "Expected http_check.use_ssl to be True (HTTPS)"
        assert hc.validate_ssl is True, (
            "Expected http_check.validate_ssl to be True"
        )
        assert hc.port == 443, f"Expected http_check.port 443, got {hc.port}"
        assert (hc.path or "/") == "/", (
            f"Expected http_check.path '/', got {hc.path!r}"
        )
        assert hc.request_method == RequestMethod.GET, (
            f"Expected http_check.request_method GET, got {hc.request_method}"
        )

        if hc.accepted_response_status_codes:
            allows_2xx = any(
                code.status_class == StatusClass.STATUS_CLASS_2XX
                or code.status_value == 200
                for code in hc.accepted_response_status_codes
            )
            assert allows_2xx, (
                "Expected accepted_response_status_codes to allow 2xx responses"
            )

        assert len(cfg.content_matchers) >= 1, (
            f"Expected at least 1 content_matcher on {uptime_check_name!r}, "
            f"found {len(cfg.content_matchers)}"
        )
        has_expected_matcher = any(
            m.content == "Example Domain"
            and m.matcher == ContentMatcherOption.CONTAINS_STRING
            for m in cfg.content_matchers
        )
        assert has_expected_matcher, (
            "Expected a content_matcher with matcher=CONTAINS_STRING and "
            "content='Example Domain'"
        )

    retry_on_gcp_propagation(_verify_uptime_check, retry_assertions=True)

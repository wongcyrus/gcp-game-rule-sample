"""Check phase: verify Cloud Monitoring alert policy threshold, operator, duration, and runbook."""
from google.cloud import monitoring_v3

from helper.gcp_tf_helper import retry_on_gcp_propagation


def _duration_seconds(dur) -> float:
    if hasattr(dur, "total_seconds"):
        return dur.total_seconds()
    return float(getattr(dur, "seconds", 0))


def test_check(json_input):
    project_id = json_input["project_id"]
    policy_display_name = json_input["policy_display_name"]
    condition_display_name = json_input["condition_display_name"]
    creds = json_input.get("credentials")

    client = monitoring_v3.AlertPolicyServiceClient(credentials=creds)
    project_name = f"projects/{project_id}"

    def _verify_alert_policy():
        matching = [
            p
            for p in client.list_alert_policies(request={"name": project_name})
            if p.display_name == policy_display_name
        ]
        assert len(matching) == 1, (
            f"Expected exactly 1 alert policy named {policy_display_name!r} in "
            f"{project_id}, found {len(matching)}"
        )
        policy = matching[0]

        assert policy.enabled is True, (
            f"Expected alert policy {policy_display_name!r} to be enabled"
        )
        assert (
            policy.combiner
            == monitoring_v3.AlertPolicy.ConditionCombinerType.OR
        ), (
            f"Expected alert policy {policy_display_name!r} combiner to be OR, "
            f"got {policy.combiner}"
        )
        assert policy.documentation.content.strip(), (
            f"Expected alert policy {policy_display_name!r} to retain a non-empty "
            f"documentation runbook"
        )

        assert len(policy.conditions) == 1, (
            f"Expected alert policy {policy_display_name!r} to have 1 condition, "
            f"found {len(policy.conditions)}"
        )
        cond = policy.conditions[0]
        assert cond.display_name == condition_display_name, (
            f"Expected condition display name {condition_display_name!r}, "
            f"got {cond.display_name!r}"
        )

        ct = cond.condition_threshold
        assert "gce_instance" in ct.filter, (
            f"Expected condition filter to target resource type 'gce_instance', "
            f"got filter={ct.filter!r}"
        )
        assert "compute.googleapis.com/instance/cpu/utilization" in ct.filter, (
            f"Expected condition filter to target metric "
            f"'compute.googleapis.com/instance/cpu/utilization', got filter={ct.filter!r}"
        )

        assert ct.comparison == monitoring_v3.ComparisonType.COMPARISON_GT, (
            f"Expected comparison operator COMPARISON_GT (greater than), "
            f"got {ct.comparison}"
        )
        assert abs(ct.threshold_value - 0.8) < 1e-6, (
            f"Expected threshold_value 0.8 (80%), got {ct.threshold_value}"
        )

        duration_sec = _duration_seconds(ct.duration)
        assert duration_sec == 300, (
            f"Expected evaluation duration of 300 seconds (5 minutes), "
            f"got {duration_sec}s"
        )

        assert len(ct.aggregations) >= 1, (
            f"Expected at least 1 aggregation configuration on condition {cond.display_name!r}"
        )
        agg = ct.aggregations[0]
        alignment_sec = _duration_seconds(agg.alignment_period)
        assert alignment_sec == 60, (
            f"Expected alignment_period of 60 seconds, got {alignment_sec}s"
        )
        assert agg.per_series_aligner == monitoring_v3.Aggregation.Aligner.ALIGN_MEAN, (
            f"Expected per_series_aligner ALIGN_MEAN, got {agg.per_series_aligner}"
        )
        assert agg.cross_series_reducer == monitoring_v3.Aggregation.Reducer.REDUCE_MEAN, (
            f"Expected cross_series_reducer REDUCE_MEAN, got {agg.cross_series_reducer}"
        )
        assert ct.trigger.count == 1, (
            f"Expected trigger count of 1, got {ct.trigger.count}"
        )

    retry_on_gcp_propagation(_verify_alert_policy, retry_assertions=True)

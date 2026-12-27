"""Check phase: verify Cloud Storage bucket lifecycle rules and versioning."""
from google.cloud import storage

from helper.gcp_tf_helper import retry_on_gcp_propagation


def test_check(json_input):
    project_id = json_input["project_id"]
    gcp_region = json_input["gcp_region"]
    bucket_name = json_input["bucket_name"]
    creds = json_input.get("credentials")

    client = storage.Client(project=project_id, credentials=creds)

    def _verify_bucket_lifecycle():
        bucket = client.get_bucket(bucket_name)

        assert bucket.location.lower() == gcp_region.lower(), (
            f"Expected bucket {bucket_name} in region {gcp_region!r}, "
            f"got {bucket.location!r}"
        )
        assert bucket.versioning_enabled is True, (
            f"Expected Object Versioning to remain enabled on bucket {bucket_name}"
        )

        rules = list(bucket.lifecycle_rules)
        assert rules, f"Expected lifecycle rules to be configured on bucket {bucket_name}"

        nearline_30_rules = []
        invalid_transition_rules = []
        noncurrent_delete_90_rules = []
        unsafe_delete_rules = []

        for rule in rules:
            action = rule.get("action", {})
            condition = rule.get("condition", {})
            action_type = action.get("type")

            if action_type == "SetStorageClass":
                storage_class = action.get("storageClass")
                age = condition.get("age")
                is_live = condition.get("isLive")
                noncurrent_days = condition.get("daysSinceNoncurrentTime")

                if (
                    storage_class == "NEARLINE"
                    and age == 30
                    and is_live is not False
                    and noncurrent_days is None
                ):
                    nearline_30_rules.append(rule)
                else:
                    invalid_transition_rules.append(rule)
            elif action_type == "Delete":
                noncurrent_days = condition.get("daysSinceNoncurrentTime")
                age = condition.get("age")
                is_live = condition.get("isLive")

                if noncurrent_days == 90 and age is None and is_live is not True:
                    noncurrent_delete_90_rules.append(rule)
                else:
                    unsafe_delete_rules.append(rule)

        assert nearline_30_rules, (
            f"Expected a lifecycle rule on {bucket_name} to transition objects "
            f"older than 30 days (age=30) to NEARLINE storage; found rules={rules!r}"
        )
        assert not invalid_transition_rules, (
            f"Found unexpected or outdated SetStorageClass lifecycle rule(s) on "
            f"{bucket_name}: {invalid_transition_rules!r}"
        )
        assert noncurrent_delete_90_rules, (
            f"Expected a lifecycle rule on {bucket_name} to delete noncurrent versions "
            f"older than 90 days (daysSinceNoncurrentTime=90); found rules={rules!r}"
        )
        assert not unsafe_delete_rules, (
            f"Found unexpected Delete lifecycle rule(s) on {bucket_name} that could "
            f"delete live objects or use the wrong retention window: {unsafe_delete_rules!r}"
        )

    retry_on_gcp_propagation(_verify_bucket_lifecycle, retry_assertions=True)

# GCP Game Rule Sample

Public sample task pack for **`gcp-game-rule-builder`** and the **GCP Stateful Grader**, demonstrating all 3 task archetypes (`create`, `modify`, `debug`) with Terraform (`hashicorp/google`), pure `google-cloud-*` Python SDK verification, Cross-Project IAM / SA Impersonation (zero SA JSON key files), and `/tmp`-isolated Terraform state.

## Task Archetypes (`tests/sample/`)

1. `001_gcs_bucket_versioning_create` (`create`): `setup.tf` enables `storage.googleapis.com` (`disable_on_destroy = false`); `answer.tf` creates a GCS bucket with `force_destroy = true`, `uniform_bucket_level_access = true`, and `versioning { enabled = true }`.
2. `002_pubsub_retention_modify` (`modify`, `answer_mode = "update_setup"`): `setup.tf` enables `pubsub.googleapis.com` and pre-creates a topic + subscription with misconfigured `message_retention_duration`; `answer.tf` updates it in-place.
3. `003_cloudrun_env_debug` (`debug`, `answer_mode = "update_setup"`): `setup.tf` enables `run.googleapis.com` and deploys a Cloud Run v2 service (`us-docker.pkg.dev/cloudrun/container/hello`) with a broken environment variable; `answer.tf` fixes it in-place.

## Static Game Manifest (`tests/sample/game_manifest.json`)

The `tests/sample/` pack ships with **30 live-verified GCP tasks** (including 4 GCP 101 starter tasks such as `188_gcs_baseline_beginner` *Create a Cloud Storage Bucket*) and a static **`game_manifest.json`** pinning each task's `pokemon_id`, `power_tier` (`0`–`5`), `starter_rank`, and `realm`.

Keeping this mapping inside the task pack repository allows adding new tasks without editing the `gcp-pocket-rpg` game engine or shuffling existing CloudMon assignments. After adding new tasks, append them cleanly with:

```bash
python ../gcp-pocket-rpg/scripts/sync_game_manifest.py --pack-dir tests/sample
python ../gcp-pocket-rpg/scripts/sync_game_manifest.py --pack-dir tests/sample --check
```

## Running Offline Static Tests

```bash
pytest static_tests -v
```

## Running Live 3-Mode Verification (Target Project B)

```bash
export GCP_TARGET_PROJECT_ID="your-sandbox-project-id"
export GCP_TARGET_REGION="us-central1"
# Optional: export GCP_TARGET_IMPERSONATE_SA="grader@your-sandbox-project-id.iam.gserviceaccount.com"

# 1. Full Answer (all tests pass)
pytest tests/sample/001_gcs_bucket_versioning_create -v

# 2. Skip Answer (test_03 skipped, test_05_check fails, test_06_cleanup passes)
SKIP_ANSWER_TESTS=True pytest tests/sample/001_gcs_bucket_versioning_create -v

# 3. Wrong Answer (test_03 passes, test_05_check fails, test_06_cleanup passes)
ANSWER_TEMPLATE_FILE=wrong_answer.tf pytest tests/sample/001_gcs_bucket_versioning_create -v
```

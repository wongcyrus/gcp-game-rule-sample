# Game 01 · GCP 101 Starter

Foundational single-resource Google Cloud 101 tasks (Cloud Storage, Pub/Sub, Secret Manager, Artifact Registry).

- **Game ID:** `game01`
- **Order:** 1
- **Total Tasks:** 4
- **Manifest:** [`game_manifest.json`](./game_manifest.json)

## Power Tier Breakdown

- **Tier 0:** 4 tasks

## Tasks

| Task ID | Title | Difficulty | Power Tier | CloudMon ID | Realm | Starter Rank | Marks | Services |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: | ---: | :--- |
| `188_gcs_baseline_beginner` | Cloud Storage Bucket Baseline Configuration | beginner | Tier 0 | #10 | Bucket Bay | 0 | 20 | project, storage |
| `191_pubsub_pull_subscription_create` | Pub/Sub Topic and Pull Subscription | beginner | Tier 0 | #19 | Pub/Sub Forest | 2 | 20 | project, pubsub |
| `194_secret_baseline_basic` | Secret Manager Baseline Secret | beginner | Tier 0 | #175 | Secret Vault | 3 | 20 | project, secretmanager |
| `197_artifact_container_catalog_create` | Artifact Registry Container Catalog | beginner | Tier 0 | #16 | Cloudlands | 1 | 20 | artifactregistry, project |

## Notes

- This `README.md` is for human readability on GitHub; `platform-api` reads `game_manifest.json` and each task's `metadata.json` directly.
- Adding a new task to this pack? Run `scripts/sync_game_manifest.py` to pin a unique unused CloudMon without altering existing entries.

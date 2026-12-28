# Game 02 · Cloud Builder

Core, intermediate, and debugging Google Cloud engineering tasks across 16+ GCP services.

- **Game ID:** `game02`
- **Order:** 2
- **Total Tasks:** 26
- **Manifest:** [`game_manifest.json`](./game_manifest.json)

## Power Tier Breakdown

- **Tier 1:** 9 tasks
- **Tier 2:** 8 tasks
- **Tier 3:** 9 tasks

## Tasks

| Task ID | Title | Difficulty | Power Tier | CloudMon ID | Realm | Starter Rank | Marks | Services |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: | ---: | :--- |
| `101_pubsub_schema_create` | Pub/Sub Avro Schema Validation | beginner | Tier 1 | #4 | Pub/Sub Forest | - | 20 | project, pubsub |
| `104_cloud_run_secret_debug` | Cloud Run Secret Manager Integration Debug | beginner | Tier 3 | #306 | Cloud Run Tower | - | 20 | iam, project, run, secretmanager |
| `107_gcs_lifecycle_modify` | Cloud Storage Lifecycle Transition Rules | beginner | Tier 2 | #281 | Bucket Bay | - | 20 | project, storage |
| `110_vpc_firewall_priority_basic` | VPC Firewall Rule Priority Precedence | beginner | Tier 1 | #133 | VPC Route | - | 20 | project, vpc |
| `113_cloud_monitoring_log_metric_debug` | Cloud Monitoring Log-Based Metric Debug | beginner | Tier 3 | #330 | Cloudlands | - | 20 | logging, project |
| `116_scheduler_oidc_modify` | Cloud Scheduler HTTP OIDC Authorization | beginner | Tier 2 | #148 | Cloud Run Tower | - | 20 | iam, project, run, scheduler |
| `119_cloud_tasks_rate_limit_create` | Cloud Tasks Queue Rate Limiting | beginner | Tier 1 | #7 | Cloudlands | - | 20 | cloudtasks, project |
| `122_bq_partition_expire_debug` | BigQuery Partitioned Table Expiration Debug | beginner | Tier 3 | #26 | BigQuery Cavern | - | 20 | bigquery, project |
| `125_artifact_cleanup_modify` | Artifact Registry Cleanup Policy Rules | beginner | Tier 2 | #259 | Cloudlands | - | 20 | artifactregistry, project |
| `128_workflows_error_handling_create` | Cloud Workflows HTTP Error Handling | beginner | Tier 1 | #158 | Cloudlands | - | 20 | project, workflows |
| `131_pubsub_dead_letter_debug` | Pub/Sub Dead-Letter Topic Routing Debug | beginner | Tier 3 | #123 | Pub/Sub Forest | - | 20 | project, pubsub |
| `134_firestore_ttl_modify` | Firestore Ephemeral Sessions TTL Policy | beginner | Tier 2 | #8 | Firestore Ruins | - | 20 | firestore, project |
| `137_log_exclusion_create` | Cloud Logging Ingestion Exclusion Filter | beginner | Tier 1 | #152 | Cloudlands | - | 20 | logging, project |
| `140_eventarc_run_routing_debug` | Eventarc Cloud Run Event Routing Debug | beginner | Tier 3 | #82 | Cloud Run Tower | - | 20 | eventarc, iam, project, run, storage |
| `143_secret_rotation_modify` | Secret Manager Automatic Rotation Configuration | beginner | Tier 2 | #305 | Pub/Sub Forest | - | 20 | project, pubsub, secretmanager |
| `146_cloud_nat_routing_create` | Cloud NAT Gateway Private Routing | beginner | Tier 1 | #81 | VPC Route | - | 20 | project, vpc |
| `149_bq_authorized_view_debug` | BigQuery Authorized View Access Debug | beginner | Tier 3 | #197 | BigQuery Cavern | - | 20 | bigquery, iam, project |
| `152_monitoring_metric_alert_modify` | Cloud Monitoring Metric Threshold Alerting | beginner | Tier 2 | #253 | Monitoring Peak | - | 20 | monitoring, project |
| `155_artifact_remote_proxy_create` | Artifact Registry Remote Repository Proxy | beginner | Tier 1 | #92 | Cloudlands | - | 20 | artifactregistry, project |
| `158_cloud_tasks_target_routing_debug` | Cloud Tasks HTTP Target Delivery & Routing Debug | beginner | Tier 3 | #112 | Cloud Run Tower | - | 20 | cloudtasks, iam, project, run |
| `161_log_sink_filter_modify` | Log Router Sink Filter Routing | beginner | Tier 2 | #17 | Bucket Bay | - | 20 | logging, project, storage |
| `164_uptime_check_create` | Cloud Monitoring Synthetic HTTP Uptime Check | beginner | Tier 1 | #25 | Monitoring Peak | - | 20 | monitoring, project |
| `167_vpc_custom_route_debug` | Troubleshoot VPC Custom Route Next-Hop Outage | beginner | Tier 3 | #212 | VPC Route | - | 20 | project, vpc |
| `170_bq_external_table_modify` | BigQuery External Table Configuration Modify | beginner | Tier 2 | #2 | BigQuery Cavern | - | 20 | bigquery, project, storage |
| `173_vpc_flow_logs_create` | VPC Subnet Flow Logs Configuration — Detailed Guide | beginner | Tier 1 | #252 | VPC Route | - | 20 | project, vpc |
| `176_pubsub_message_filter_debug` | Pub/Sub Subscription Message Filtering Debug | beginner | Tier 3 | #126 | Pub/Sub Forest | - | 20 | project, pubsub |

## Notes

- This `README.md` is for human readability on GitHub; `platform-api` reads `game_manifest.json` and each task's `metadata.json` directly.
- Adding a new task to this pack? Run `scripts/sync_game_manifest.py` to pin a unique unused CloudMon without altering existing entries.

# Cloud Tasks Queue Rate Limiting

## Scenario
Your backend services in project `{{project_id}}` offload webhook notifications to a third-party partner API that enforces strict concurrency and throughput limits. To prevent overwhelming the downstream endpoint during traffic spikes while ensuring transient failures recover gracefully, you must create a rate-limited Google Cloud Tasks push queue with explicit exponential backoff retry parameters.

## Requirements
1. Create a Cloud Tasks push queue named `{{queue_name}}` in region `{{gcp_region}}`.
2. Configure the queue's **Rate limits**:
   - **Max dispatches per second**: `5`
   - **Max concurrent dispatches**: `2`
3. Configure the queue's **Retry parameters**:
   - **Max attempts**: `5`
   - **Min backoff**: `2s`
   - **Max backoff**: `60s`
   - **Max doublings**: `3`

## Success Criteria
- Cloud Tasks queue `{{queue_name}}` exists in location `{{gcp_region}}` and is in the `RUNNING` state.
- Rate limits are set to `5` dispatches per second and `2` concurrent dispatches.
- Retry configuration enforces `5` max attempts, `2s` min backoff, `60s` max backoff, and `3` max doublings.

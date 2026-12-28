# Cloud Tasks Queue Rate Limiting

## Overview
In this task, you will create a new Google Cloud Tasks push queue named `{{queue_name}}` in region `{{gcp_region}}` within project `{{project_id}}`. You will configure explicit dispatch rate limits (`5` dispatches per second and `2` concurrent dispatches) alongside an exponential backoff retry policy (`5` max attempts, `2s` min backoff, `60s` max backoff, `3` max doublings) so background work cannot overload downstream APIs.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Cloud Tasks in the Google Cloud Console**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and search for **Cloud Tasks** in the top search bar, then select **Cloud Tasks** (Queues).

2. **Start Creating a Push Queue**
   - Click **Create push queue**.
   - In **Queue name** (Name), enter `{{queue_name}}`.
   - Under **Region** (Location), select `{{gcp_region}}`.

3. **Configure Rate Limits**
   - Expand **Show advanced configuration** (or scroll to the **Rate limits** section).
   - Set **Max dispatches per second** (Max rate) to `5`.
   - Set **Max concurrent dispatches** to `2`.

4. **Configure Retry Parameters**
   - In the **Retry parameters** section, configure the following values:
     - **Max attempts**: `5`
     - **Min backoff**: `2` seconds (`2s`)
     - **Max backoff**: `60` seconds (`60s`)
     - **Max doublings**: `3`
   - Click **Create** to provision the queue.

## Verify Before Submitting

1. **Inspect Queue Status and Location**
   - On the **Cloud Tasks** > **Queues** page, confirm `{{queue_name}}` appears in location `{{gcp_region}}` with status **Running**.

2. **Confirm Rate Limits and Retry Parameters**
   - Click `{{queue_name}}` and open the **Configuration** (or **Queue details**) tab.
   - Verify **Max dispatches per second** is `5` and **Max concurrent dispatches** is `2`.
   - Verify **Max attempts** is `5`, **Min backoff** is `2s`, **Max backoff** is `60s`, and **Max doublings** is `3`.

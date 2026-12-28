# BigQuery Partitioned Table Expiration Debug

## Diagnosis
BigQuery table `{{table_id}}` in dataset `{{dataset_id}}` (project `{{project_id}}`, region `{{gcp_region}}`) is currently partitioned by `DAY` on `event_date`, but has two misconfigurations:
1. **Require partition filter** (`require_partition_filter`) is enabled (`true`), causing any SQL query that omits a `WHERE event_date ...` predicate to fail immediately.
2. **Partition expiration** is set to only **1 day** (`86400000` ms), causing recently ingested historical partitions to expire prematurely.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Partitioned Table in BigQuery Studio**
   - Sign in to the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and navigate to **BigQuery** > **Studio**.
   - In the **Explorer** pane on the left, expand `{{project_id}}` > `{{dataset_id}}` and click table `{{table_id}}`.
   - Select the **Details** tab and review **Storage info**: confirm **Partitioned by** is `Day` on field `event_date`, **Partition expiration** is `1 day`, and **Partition filter** is `Required`.

2. **Extend Partition Expiration in Table Details**
   - On the **Details** tab of `{{table_id}}`, click **Edit details** (pencil icon).
   - Locate **Partition expiration**, update the retention period from `1` day to `30` days (`2592000000` ms), and click **Save**.

3. **Disable the Mandatory Partition Filter in BigQuery Studio**
   - Open a new **SQL query** tab in BigQuery Studio (`+` icon) and confirm the query processing location matches region `{{gcp_region}}` (under **More** > **Query settings** > **Processing location**, or automatically inferred from dataset `{{dataset_id}}`).
   - Run the following BigQuery SQL statement in the BigQuery Studio editor to disable **Require partition filter** (`false`) while confirming the 30-day partition expiration:
     ```sql
     ALTER TABLE `{{project_id}}.{{dataset_id}}.{{table_id}}`
     SET OPTIONS (
       require_partition_filter = false,
       partition_expiration_days = 30
     );
     ```
   - Click **Run** and wait for the statement to complete without errors.

## Verify Before Submitting

1. **Confirm Updated Partition Properties in Table Details**
   - Return to `{{project_id}}` > `{{dataset_id}}` > `{{table_id}}` in the **Explorer** pane and open the **Details** tab (click **Refresh** if needed).
   - Confirm **Partitioned by** still shows `Day` on `event_date`, **Partition expiration** shows `30 days`, and **Partition filter** is no longer `Required`.

2. **Confirm Filterless Queries Succeed in BigQuery Studio**
   - In a BigQuery Studio **SQL query** tab, run a query without a `WHERE event_date` filter:
     ```sql
     SELECT COUNT(*) AS total_events
     FROM `{{project_id}}.{{dataset_id}}.{{table_id}}`;
     ```
   - Confirm the query executes successfully without raising a partition-filter error.

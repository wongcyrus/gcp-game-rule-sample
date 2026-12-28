# BigQuery Authorized View Access Debug

## Diagnosis
Reporting view `{{reporting_view_id}}` in dataset `{{reporting_dataset_id}}` (project `{{project_id}}`, region `{{gcp_region}}`) queries raw order records from `{{source_dataset_id}}.{{source_table_id}}`. Although service account `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` has **BigQuery Data Viewer** access on `{{reporting_dataset_id}}`, BigQuery requires the view itself to be explicitly added to the **Authorized views** list on source dataset `{{source_dataset_id}}`. Without that authorization, any consumer without direct access to `{{source_dataset_id}}` fails with an access-denied error when querying the view.

Do **not** fix this by granting `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` direct permissions on `{{source_dataset_id}}`, because that would expose sensitive `customer_email` rows in `{{source_table_id}}`.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Reporting View and Source Dataset in BigQuery Studio**
   - Sign in to the Google Cloud Console and verify project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and navigate to **BigQuery** > **Studio**.
   - In the **Explorer** pane on the left, expand `{{project_id}}` > `{{reporting_dataset_id}}` and click view `{{reporting_view_id}}`.
   - Select the **Details** tab to confirm its SQL query aggregates `order_count` and `total_amount` from `{{project_id}}.{{source_dataset_id}}.{{source_table_id}}` in region `{{gcp_region}}` without selecting `customer_email`.

2. **Check Current Dataset Permissions on the Source Dataset**
   - In the **Explorer** pane, click source dataset `{{source_dataset_id}}` (or click the **⋮** menu next to `{{source_dataset_id}}` and select **Open**).
   - Click **Sharing** > **Permissions** in the dataset toolbar and verify that `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` is **not** listed with direct access to `{{source_dataset_id}}`. Close the permissions panel.

3. **Authorize the Reporting View on the Source Dataset**
   - With source dataset `{{source_dataset_id}}` open, click **Sharing** > **Authorize views** in the dataset toolbar.
   - In the **Authorize views** panel, specify the reporting view:
     - **Authorized views** / view selector: `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}`
   - Click **Add authorization** to add `{{reporting_view_id}}` to the list of authorized views, then click **Save** (or **Close** after saving).

## Verify Before Submitting

1. **Confirm the Authorized View Entry**
   - In **BigQuery** > **Studio**, open `{{source_dataset_id}}` and click **Sharing** > **Authorize views**.
   - Verify that `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}` appears in the **Authorized views** list.
   - Open **Sharing** > **Permissions** on `{{source_dataset_id}}` and confirm `{{viewer_sa_id}}@{{project_id}}.iam.gserviceaccount.com` still has no direct role on the source dataset, while `{{reporting_dataset_id}}` > **Sharing** > **Permissions** still lists it under **BigQuery Data Viewer**.

2. **Confirm View Query Execution in BigQuery Studio**
   - Open a new **SQL query** tab in BigQuery Studio (`+` icon) and run:
     ```sql
     SELECT region, order_count, total_amount
     FROM `{{project_id}}.{{reporting_dataset_id}}.{{reporting_view_id}}`
     ORDER BY region;
     ```
   - Verify the query succeeds and returns aggregated rows by `region` without exposing `customer_email`.

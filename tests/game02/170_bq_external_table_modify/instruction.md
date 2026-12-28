# BigQuery External Table Configuration Modify

## Diagnosis
BigQuery external table `{{table_id}}` in dataset `{{dataset_id}}` (project `{{project_id}}`, region `{{gcp_region}}`) reads CSV data directly from `gs://{{bucket_name}}/orders.csv`, but has two misconfigurations in its external data settings:
1. **Header rows to skip** (`skip_leading_rows`) is set to `0`, causing BigQuery to treat the column header row (`order_id,customer_id,amount,order_date`) as a data record and fail when parsing numeric (`amount`) and date (`order_date`) fields.
2. **Schema autodetect** (`autodetect`) is disabled (`false`), preventing BigQuery from automatically inferring column types from the Cloud Storage CSV file.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the Source CSV File in Cloud Storage**
   - Sign in to the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Cloud Storage** > **Buckets**.
   - Click bucket `{{bucket_name}}` and select `orders.csv` to verify that line 1 is the header row (`order_id,customer_id,amount,order_date`) followed by 3 order records.

2. **Inspect the External Table Configuration in BigQuery Studio**
   - Open the navigation menu (**☰**) and navigate to **BigQuery** > **Studio**.
   - In the **Explorer** pane on the left, expand `{{project_id}}` > `{{dataset_id}}` and click table `{{table_id}}`.
   - Select the **Details** tab and scroll to **External data configuration**:
     - Confirm **Source URI(s)** is `gs://{{bucket_name}}/orders.csv` and **File format** is `CSV`.
     - Observe that **Autodetect schema** is `false` and **Header rows to skip** is `0`.
   - Click **Query** (or open a new **SQL query** tab) and run ``SELECT * FROM `{{project_id}}.{{dataset_id}}.{{table_id}}`;`` to observe the schema conversion error triggered by the header row.

3. **Update the External Table Configuration in BigQuery Studio**
   - In BigQuery Studio, open a **SQL query** tab (`+` icon) and ensure the query location matches `{{gcp_region}}` (BigQuery infers this automatically from dataset `{{dataset_id}}`, or set it under **More** > **Query settings** > **Processing location**).
   - Run the following SQL statement to update `{{table_id}}` with `skip_leading_rows = 1` and `autodetect = true`:
     ```sql
     CREATE OR REPLACE EXTERNAL TABLE `{{project_id}}.{{dataset_id}}.{{table_id}}`
     OPTIONS (
       format = 'CSV',
       uris = ['gs://{{bucket_name}}/orders.csv'],
       skip_leading_rows = 1,
       autodetect = true
     );
     ```
   - Click **Run** and wait for the job to complete successfully.

## Verify Before Submitting

1. **Confirm Updated External Data Settings in Details**
   - In the **Explorer** pane, select `{{project_id}}` > `{{dataset_id}}` > `{{table_id}}` and open the **Details** tab (click **Refresh** if needed).
   - Under **External data configuration**, confirm **Source URI(s)** is `gs://{{bucket_name}}/orders.csv`, **File format** is `CSV`, **Autodetect schema** is `true`, and **Header rows to skip** is `1`.

2. **Confirm Query Execution Without Errors**
   - In a BigQuery Studio **SQL query** tab, run:
     ```sql
     SELECT order_id, customer_id, amount, order_date
     FROM `{{project_id}}.{{dataset_id}}.{{table_id}}`
     ORDER BY order_id;
     ```
   - Confirm the query finishes without schema conversion errors and returns exactly 3 rows (`ORD-1001`, `ORD-1002`, and `ORD-1003`) with numeric `amount` values and `DATE` values.

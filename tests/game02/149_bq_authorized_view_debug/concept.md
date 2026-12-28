# BigQuery Authorized Views

## What Is an Authorized View?
In BigQuery, a **standard view** is a virtual table defined by a SQL query. By default, querying a view requires the caller to have read (`bigquery.tables.getData`) permissions not only on the view's dataset, but also on every underlying source table referenced by the view's SQL query.

An **authorized view** breaks that requirement safely: it allows a source dataset owner to delegate query access for a specific view without granting callers direct permissions on the underlying source dataset or tables.

## How Authorized Views Enforce Least Privilege
Consider a common analytics architecture with two datasets:
- **Source dataset**: Holds raw operational tables containing personally identifiable information (PII) such as customer email addresses, phone numbers, or payment metadata. Only data engineering pipelines and administrators have direct IAM access here.
- **Reporting dataset**: Holds curated views that filter out PII, mask sensitive columns, or compute `GROUP BY` aggregations. Analysts, dashboards, or service accounts are granted `roles/bigquery.dataViewer` only on the reporting dataset (plus `roles/bigquery.jobUser` at the project level to execute query jobs).

When the source dataset lists the reporting view in its **Authorized views** access list:
1. BigQuery verifies that the caller has read permission on the reporting view's dataset (`roles/bigquery.dataViewer`).
2. BigQuery checks that the reporting view is registered as an authorized view on the source dataset.
3. BigQuery executes the view's SQL query against the source table on the caller's behalf, returning only the columns and aggregations defined by the view.
4. Direct queries against the underlying source table by that caller continue to fail with **Access Denied**.

## Common Misconfigurations and Troubleshooting
- **Missing view authorization on the source dataset**: Granting `BigQuery Data Viewer` on the reporting dataset alone is not enough. If the view is not added to the source dataset's **Authorized views** list, callers receive `Access Denied: Dataset ...: User does not have permission to query table ...`.
- **Over-permissive workaround**: Granting `BigQuery Data Viewer` directly on the source dataset silences the error but defeats data isolation, exposing all raw tables and PII columns to reporting consumers.
- **Cross-region mismatch**: Both the source table and the reporting view must reside in compatible BigQuery locations (for example, the same regional location) for queries through the view to execute.

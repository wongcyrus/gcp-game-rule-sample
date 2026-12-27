# BigQuery External Tables Backed by Cloud Storage

## Overview
A BigQuery **external table** allows you to query structured or semi-structured data stored outside BigQuery—such as CSV, JSON, Parquet, Avro, or ORC files in **Cloud Storage**—without loading or duplicating the data into BigQuery-managed storage. This enables **zero-ETL** querying, which is ideal for staging datasets, infrequent ad-hoc analysis, or data lakes where Cloud Storage remains the system of record.

## Key External Data Configuration Options for CSV
When defining an external table over CSV files in Cloud Storage, BigQuery relies on the external data configuration to parse incoming bytes correctly at query time:

- **Source URIs (`uris`)**: One or more Cloud Storage object paths or wildcard URIs (for example, `gs://my-bucket/data/*.csv`) located in the same region as the BigQuery dataset.
- **File Format (`format`)**: Specifies the encoding of the source files, such as `CSV`.
- **Header Rows to Skip (`skip_leading_rows`)**: Tells BigQuery how many lines at the top of each CSV file contain column headers rather than data. If left at `0` on a file with a header line, BigQuery attempts to parse column names (such as `"amount"` or `"order_date"`) as typed data values, causing **schema conversion errors** (`Could not parse ...`) during query execution.
- **Schema Autodetect (`autodetect`)**: Instructs BigQuery to sample the source file and infer column names and data types automatically (`STRING`, `INT64`, `FLOAT64`, `DATE`, etc.). When combined with `skip_leading_rows = 1`, BigQuery uses the skipped header line for column names and infers types from the data rows below it.

## Native vs. External Tables
- **Storage & Performance**: Native BigQuery tables store data in Capacitor columnar format inside BigQuery storage for optimal query speed, partitioning, clustering, and DML support. External tables read directly from Cloud Storage on every query, which avoids ingestion jobs and storage duplication at the cost of higher query latency and read-only SQL semantics.
- **Location Matching**: A BigQuery dataset and the Cloud Storage bucket referenced by its external tables must reside in compatible geographic locations (such as the same single region) to avoid cross-region data transfer failures.

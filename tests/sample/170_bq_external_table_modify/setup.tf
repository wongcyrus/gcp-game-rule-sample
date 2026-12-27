variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "bigquery" {
  project                    = var.project_id
  service                    = "bigquery.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "storage" {
  project                    = var.project_id
  service                    = "storage.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_storage_bucket" "main" {
  project                     = var.project_id
  name                        = "{{bucket_name}}"
  location                    = var.gcp_region
  force_destroy               = true
  uniform_bucket_level_access = true

  depends_on = [google_project_service.storage]
}

resource "google_storage_bucket_object" "orders_csv" {
  name         = "orders.csv"
  bucket       = google_storage_bucket.main.name
  content_type = "text/csv"
  content      = <<-EOT
    order_id,customer_id,amount,order_date
    ORD-1001,CUST-42,149.95,2025-01-15
    ORD-1002,CUST-88,75.50,2025-01-16
    ORD-1003,CUST-19,210.00,2025-01-17
  EOT
}

resource "google_bigquery_dataset" "main" {
  project                    = var.project_id
  dataset_id                 = "{{dataset_id}}"
  location                   = var.gcp_region
  description                = "Dataset for Cloud Storage backed external analytics tables"
  delete_contents_on_destroy = true

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_table" "main" {
  project             = var.project_id
  dataset_id          = google_bigquery_dataset.main.dataset_id
  table_id            = "{{table_id}}"
  deletion_protection = false

  schema = jsonencode([
    {
      name = "order_id"
      type = "STRING"
      mode = "NULLABLE"
    },
    {
      name = "customer_id"
      type = "STRING"
      mode = "NULLABLE"
    },
    {
      name = "amount"
      type = "FLOAT"
      mode = "NULLABLE"
    },
    {
      name = "order_date"
      type = "DATE"
      mode = "NULLABLE"
    }
  ])

  external_data_configuration {
    autodetect    = false
    source_format = "CSV"
    source_uris   = ["gs://${google_storage_bucket.main.name}/${google_storage_bucket_object.orders_csv.name}"]

    csv_options {
      quote             = "\""
      skip_leading_rows = 0
    }
  }
}

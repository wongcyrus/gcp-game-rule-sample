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

resource "google_bigquery_dataset" "main" {
  project                    = var.project_id
  dataset_id                 = "{{dataset_id}}"
  location                   = var.gcp_region
  description                = "Analytics dataset for partitioned event ingestion"
  delete_contents_on_destroy = true

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_table" "main" {
  project                  = var.project_id
  dataset_id               = google_bigquery_dataset.main.dataset_id
  table_id                 = "{{table_id}}"
  deletion_protection      = false
  require_partition_filter = false

  time_partitioning {
    type          = "DAY"
    field         = "event_date"
    expiration_ms = 2592000000
  }

  schema = jsonencode([
    {
      name = "event_id"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "event_date"
      type = "DATE"
      mode = "REQUIRED"
    },
    {
      name = "event_type"
      type = "STRING"
      mode = "NULLABLE"
    },
    {
      name = "payload"
      type = "STRING"
      mode = "NULLABLE"
    }
  ])
}

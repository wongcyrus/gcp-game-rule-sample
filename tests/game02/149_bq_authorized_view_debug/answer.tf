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

resource "google_project_service" "iam" {
  project                    = var.project_id
  service                    = "iam.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_service_account" "viewer" {
  project      = var.project_id
  account_id   = "{{viewer_sa_id}}"
  display_name = "Reporting View Consumer"

  depends_on = [google_project_service.iam]
}

resource "google_project_iam_member" "viewer_job_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.viewer.email}"
}

resource "google_bigquery_dataset" "source" {
  project                    = var.project_id
  dataset_id                 = "{{source_dataset_id}}"
  location                   = var.gcp_region
  description                = "Sensitive source dataset containing raw order records"
  delete_contents_on_destroy = true

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_table" "source_table" {
  project             = var.project_id
  dataset_id          = google_bigquery_dataset.source.dataset_id
  table_id            = "{{source_table_id}}"
  deletion_protection = false

  schema = jsonencode([
    {
      name = "order_id"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "customer_email"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "region"
      type = "STRING"
      mode = "REQUIRED"
    },
    {
      name = "amount"
      type = "FLOAT64"
      mode = "REQUIRED"
    }
  ])
}

resource "google_bigquery_dataset" "reporting" {
  project                    = var.project_id
  dataset_id                 = "{{reporting_dataset_id}}"
  location                   = var.gcp_region
  description                = "Reporting dataset exposing aggregated views"
  delete_contents_on_destroy = true

  depends_on = [google_project_service.bigquery]
}

resource "google_bigquery_dataset_iam_member" "reporting_viewer" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.reporting.dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = "serviceAccount:${google_service_account.viewer.email}"
}

resource "google_bigquery_table" "reporting_view" {
  project             = var.project_id
  dataset_id          = google_bigquery_dataset.reporting.dataset_id
  table_id            = "{{reporting_view_id}}"
  deletion_protection = false

  view {
    query          = "SELECT region, COUNT(*) AS order_count, SUM(amount) AS total_amount FROM `${var.project_id}.${google_bigquery_dataset.source.dataset_id}.${google_bigquery_table.source_table.table_id}` GROUP BY region"
    use_legacy_sql = false
  }
}

resource "google_bigquery_dataset_access" "authorized_view" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.source.dataset_id

  view {
    project_id = var.project_id
    dataset_id = google_bigquery_dataset.reporting.dataset_id
    table_id   = google_bigquery_table.reporting_view.table_id
  }
}

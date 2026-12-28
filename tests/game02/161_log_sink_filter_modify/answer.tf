variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "logging" {
  project                    = var.project_id
  service                    = "logging.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "storage" {
  project                    = var.project_id
  service                    = "storage.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_storage_bucket" "sink_bucket" {
  name                        = "{{bucket_name}}"
  project                     = var.project_id
  location                    = var.gcp_region
  uniform_bucket_level_access = true
  force_destroy               = true

  depends_on = [google_project_service.storage]
}

resource "google_logging_project_sink" "main" {
  name                   = "{{sink_name}}"
  project                = var.project_id
  destination            = "storage.googleapis.com/${google_storage_bucket.sink_bucket.name}"
  description            = "Log Router sink exporting WARNING and higher severity telemetry to Cloud Storage"
  filter                 = "severity >= WARNING"
  unique_writer_identity = true
  disabled               = false

  depends_on = [google_project_service.logging]
}

resource "google_storage_bucket_iam_member" "sink_writer" {
  bucket = google_storage_bucket.sink_bucket.name
  role   = "roles/storage.objectCreator"
  member = google_logging_project_sink.main.writer_identity
}

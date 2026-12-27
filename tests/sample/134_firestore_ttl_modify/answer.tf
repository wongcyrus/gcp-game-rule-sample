variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "firestore" {
  project                    = var.project_id
  service                    = "firestore.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_firestore_database" "main" {
  project         = var.project_id
  name            = "{{database_id}}"
  location_id     = var.gcp_region
  type            = "FIRESTORE_NATIVE"
  deletion_policy = "DELETE"

  depends_on = [google_project_service.firestore]
}

resource "google_firestore_field" "ttl_policy" {
  project    = var.project_id
  database   = google_firestore_database.main.name
  collection = "{{collection_name}}"
  field      = "{{ttl_field}}"
  skip_wait  = true

  ttl_config {}
}

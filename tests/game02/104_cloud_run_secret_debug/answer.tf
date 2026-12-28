variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "run" {
  project                    = var.project_id
  service                    = "run.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "secretmanager" {
  project                    = var.project_id
  service                    = "secretmanager.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "iam" {
  project                    = var.project_id
  service                    = "iam.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_service_account" "runtime" {
  project      = var.project_id
  account_id   = "{{service_account_id}}"
  display_name = "Cloud Run Secret Runtime SA"
  depends_on   = [google_project_service.iam]
}

resource "google_secret_manager_secret" "main" {
  project   = var.project_id
  secret_id = "{{secret_id}}"

  replication {
    auto {}
  }

  depends_on = [google_project_service.secretmanager]
}

resource "google_secret_manager_secret_version" "main" {
  secret      = google_secret_manager_secret.main.id
  secret_data = "demo-integration-token-v1"
}

resource "google_secret_manager_secret_iam_member" "runtime_access" {
  project   = var.project_id
  secret_id = google_secret_manager_secret.main.secret_id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.runtime.email}"
}

resource "google_cloud_run_v2_service" "main" {
  project             = var.project_id
  name                = "{{service_name}}"
  location            = var.gcp_region
  deletion_protection = false

  template {
    service_account = google_service_account.runtime.email

    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      env {
        name = "APP_API_KEY"
        value_source {
          secret_key_ref {
            secret  = google_secret_manager_secret.main.secret_id
            version = "latest"
          }
        }
      }
    }
  }

  depends_on = [
    google_project_service.run,
    google_secret_manager_secret_version.main,
    google_secret_manager_secret_iam_member.runtime_access,
  ]
}

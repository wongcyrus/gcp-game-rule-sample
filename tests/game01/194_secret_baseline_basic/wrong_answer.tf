variable "project_id" {
  description = "GCP project ID"
  type        = string
}

variable "gcp_region" {
  description = "GCP region"
  type        = string
}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_secret_manager_secret" "main" {
  secret_id = "{{secret_id}}"

  replication {
    user_managed {
      replicas {
        location = var.gcp_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "main" {
  secret      = google_secret_manager_secret.main.id
  secret_data = "{{secret_value}}"
}

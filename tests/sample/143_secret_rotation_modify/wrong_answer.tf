variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

provider "google-beta" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "secretmanager" {
  project                    = var.project_id
  service                    = "secretmanager.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "pubsub" {
  project                    = var.project_id
  service                    = "pubsub.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service_identity" "secretmanager" {
  provider = google-beta
  project  = var.project_id
  service  = "secretmanager.googleapis.com"

  depends_on = [google_project_service.secretmanager]
}

resource "time_sleep" "wait_secretmanager_sa" {
  create_duration = "20s"

  depends_on = [google_project_service_identity.secretmanager]
}

resource "google_pubsub_topic" "rotation" {
  project = var.project_id
  name    = "{{topic_name}}"

  depends_on = [google_project_service.pubsub]
}

resource "google_pubsub_topic_iam_member" "secretmanager_publisher" {
  project = var.project_id
  topic   = google_pubsub_topic.rotation.name
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${google_project_service_identity.secretmanager.email}"

  depends_on = [time_sleep.wait_secretmanager_sa]
}

resource "google_secret_manager_secret" "main" {
  project   = var.project_id
  secret_id = "{{secret_id}}"

  replication {
    auto {}
  }

  topics {
    name = google_pubsub_topic.rotation.id
  }

  rotation {
    rotation_period    = "7776000s"
    next_rotation_time = timeadd(timestamp(), "2160h")
  }

  lifecycle {
    ignore_changes = [rotation[0].next_rotation_time]
  }

  depends_on = [
    google_project_service.secretmanager,
    google_pubsub_topic_iam_member.secretmanager_publisher,
  ]
}

resource "google_secret_manager_secret_version" "initial" {
  secret      = google_secret_manager_secret.main.id
  secret_data = "initial-placeholder-credential-v1"
}

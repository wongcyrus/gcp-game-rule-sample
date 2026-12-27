variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "eventarc" {
  project                    = var.project_id
  service                    = "eventarc.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "run" {
  project                    = var.project_id
  service                    = "run.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "storage" {
  project                    = var.project_id
  service                    = "storage.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "pubsub" {
  project                    = var.project_id
  service                    = "pubsub.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "iam" {
  project                    = var.project_id
  service                    = "iam.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "logging" {
  project                    = var.project_id
  service                    = "logging.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "time_sleep" "wait_eventarc_sa" {
  create_duration = "90s"

  depends_on = [
    google_project_service.eventarc,
    google_project_service.run,
    google_project_service.storage,
    google_project_service.pubsub,
    google_project_service.iam,
    google_project_service.logging,
  ]
}

data "google_storage_project_service_account" "gcs_account" {
  project    = var.project_id
  depends_on = [google_project_service.storage]
}

resource "google_project_iam_member" "gcs_pubsub_publisher" {
  project = var.project_id
  role    = "roles/pubsub.publisher"
  member  = "serviceAccount:${data.google_storage_project_service_account.gcs_account.email_address}"
}

resource "google_service_account" "trigger" {
  project      = var.project_id
  account_id   = "{{service_account_id}}"
  display_name = "Eventarc Trigger Invoker SA"
  depends_on   = [google_project_service.iam]
}

resource "google_project_iam_member" "trigger_event_receiver" {
  project = var.project_id
  role    = "roles/eventarc.eventReceiver"
  member  = "serviceAccount:${google_service_account.trigger.email}"
}

resource "google_storage_bucket" "source" {
  project                     = var.project_id
  name                        = "{{bucket_name}}"
  location                    = var.gcp_region
  uniform_bucket_level_access = true
  force_destroy               = true

  depends_on = [google_project_service.storage]
}

resource "google_cloud_run_v2_service" "main" {
  project             = var.project_id
  name                = "{{service_name}}"
  location            = var.gcp_region
  deletion_protection = false

  template {
    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"
    }
  }

  depends_on = [google_project_service.run]
}

resource "google_cloud_run_v2_service_iam_member" "trigger_invoker" {
  project  = var.project_id
  location = var.gcp_region
  name     = google_cloud_run_v2_service.main.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.trigger.email}"
}

resource "google_eventarc_trigger" "main" {
  project  = var.project_id
  name     = "{{trigger_name}}"
  location = var.gcp_region

  matching_criteria {
    attribute = "type"
    value     = "google.cloud.storage.object.v1.metadataUpdated"
  }

  matching_criteria {
    attribute = "bucket"
    value     = google_storage_bucket.source.name
  }

  destination {
    cloud_run_service {
      service = google_cloud_run_v2_service.main.name
      region  = var.gcp_region
      path    = "/events"
    }
  }

  service_account = google_service_account.trigger.email

  depends_on = [
    time_sleep.wait_eventarc_sa,
    google_project_service.eventarc,
    google_project_service.pubsub,
    google_project_iam_member.gcs_pubsub_publisher,
    google_project_iam_member.trigger_event_receiver,
    google_cloud_run_v2_service_iam_member.trigger_invoker,
  ]
}

variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "cloudtasks" {
  project                    = var.project_id
  service                    = "cloudtasks.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "run" {
  project                    = var.project_id
  service                    = "run.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_project_service" "iam" {
  project                    = var.project_id
  service                    = "iam.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_service_account" "invoker" {
  account_id   = "{{sa_id}}"
  display_name = "Cloud Tasks OIDC Invoker"

  depends_on = [google_project_service.iam]
}

resource "google_cloud_run_v2_service" "receiver" {
  name                = "{{service_name}}"
  location            = var.gcp_region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = false

  template {
    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"
    }
  }

  depends_on = [google_project_service.run]
}

resource "google_cloud_run_v2_service_iam_member" "invoker" {
  project  = var.project_id
  location = var.gcp_region
  name     = google_cloud_run_v2_service.receiver.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.invoker.email}"
}

resource "google_cloud_tasks_queue" "main" {
  name          = "{{queue_name}}"
  location      = var.gcp_region
  desired_state = "RUNNING"

  rate_limits {
    max_dispatches_per_second = 10
    max_concurrent_dispatches = 5
  }

  retry_config {
    max_attempts  = 10
    min_backoff   = "5s"
    max_backoff   = "60s"
    max_doublings = 3
  }

  stackdriver_logging_config {
    sampling_ratio = 1.0
  }

  depends_on = [google_project_service.cloudtasks]
}

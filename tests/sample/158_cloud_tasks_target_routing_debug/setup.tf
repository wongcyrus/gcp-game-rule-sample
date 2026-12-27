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
  ingress             = "INGRESS_TRAFFIC_INTERNAL_ONLY"
  deletion_protection = false

  template {
    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"
    }
  }

  depends_on = [google_project_service.run]
}

resource "google_cloud_tasks_queue" "main" {
  name          = "{{queue_name}}"
  location      = var.gcp_region
  desired_state = "PAUSED"

  rate_limits {
    max_dispatches_per_second = 1
    max_concurrent_dispatches = 1
  }

  retry_config {
    max_attempts  = 2
    min_backoff   = "5s"
    max_backoff   = "60s"
    max_doublings = 3
  }

  stackdriver_logging_config {
    sampling_ratio = 0.0
  }

  depends_on = [google_project_service.cloudtasks]
}

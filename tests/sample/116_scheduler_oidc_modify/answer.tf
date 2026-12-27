variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "cloudscheduler" {
  project                    = var.project_id
  service                    = "cloudscheduler.googleapis.com"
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
  project      = var.project_id
  account_id   = "{{service_account_id}}"
  display_name = "Cloud Scheduler OIDC Invoker"

  depends_on = [google_project_service.iam]
}

resource "google_cloud_run_v2_service" "target" {
  project             = var.project_id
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
  name     = google_cloud_run_v2_service.target.name
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.invoker.email}"
}

resource "google_cloud_scheduler_job" "main" {
  project          = var.project_id
  region           = var.gcp_region
  name             = "{{job_name}}"
  description      = "Scheduled sync job targeting internal Cloud Run service"
  schedule         = "*/15 * * * *"
  time_zone        = "America/New_York"
  attempt_deadline = "180s"

  retry_config {
    retry_count          = 3
    max_retry_duration   = "600s"
    min_backoff_duration = "10s"
    max_backoff_duration = "300s"
    max_doublings        = 3
  }

  http_target {
    http_method = "POST"
    uri         = google_cloud_run_v2_service.target.uri

    oidc_token {
      service_account_email = google_service_account.invoker.email
      audience              = google_cloud_run_v2_service.target.uri
    }
  }

  depends_on = [
    google_project_service.cloudscheduler,
    google_cloud_run_v2_service_iam_member.invoker,
  ]
}

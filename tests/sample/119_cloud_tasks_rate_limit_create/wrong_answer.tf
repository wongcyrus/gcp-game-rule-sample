variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_cloud_tasks_queue" "main" {
  name     = "{{queue_name}}"
  location = var.gcp_region

  rate_limits {
    max_dispatches_per_second = 50
    max_concurrent_dispatches = 20
  }

  retry_config {
    max_attempts  = 5
    min_backoff   = "2s"
    max_backoff   = "60s"
    max_doublings = 3
  }
}

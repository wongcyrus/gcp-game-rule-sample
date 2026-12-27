variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "pubsub" {
  project                    = var.project_id
  service                    = "pubsub.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_pubsub_topic" "main" {
  project    = var.project_id
  name       = "{{topic_name}}"
  depends_on = [google_project_service.pubsub]
}

resource "google_pubsub_subscription" "main" {
  project              = var.project_id
  name                 = "{{subscription_name}}"
  topic                = google_pubsub_topic.main.id
  ack_deadline_seconds = 10
  filter               = "attributes.severity = \"CRITICAL\""
}

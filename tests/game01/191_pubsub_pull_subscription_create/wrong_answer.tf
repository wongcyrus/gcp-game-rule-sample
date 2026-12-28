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

resource "google_pubsub_topic" "main" {
  name = "{{topic_name}}"
}

resource "google_pubsub_subscription" "main" {
  name  = "{{subscription_name}}"
  topic = google_pubsub_topic.main.id

  push_config {
    push_endpoint = "https://example.com/push"
  }
}

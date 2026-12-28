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

data "google_project" "current" {
  project_id = var.project_id
}

resource "google_pubsub_topic" "main" {
  project    = var.project_id
  name       = "{{topic_name}}"
  depends_on = [google_project_service.pubsub]
}

resource "google_pubsub_topic" "dead_letter" {
  project    = var.project_id
  name       = "{{dlq_topic_name}}"
  depends_on = [google_project_service.pubsub]
}

resource "google_pubsub_topic" "legacy_dlq" {
  project    = var.project_id
  name       = "{{legacy_topic_name}}"
  depends_on = [google_project_service.pubsub]
}

resource "google_pubsub_subscription" "dead_letter" {
  project              = var.project_id
  name                 = "{{dlq_subscription_name}}"
  topic                = google_pubsub_topic.dead_letter.id
  ack_deadline_seconds = 10
}

resource "google_pubsub_subscription" "main" {
  project              = var.project_id
  name                 = "{{subscription_name}}"
  topic                = google_pubsub_topic.main.id
  ack_deadline_seconds = 10

  dead_letter_policy {
    dead_letter_topic     = google_pubsub_topic.legacy_dlq.id
    max_delivery_attempts = 100
  }
}

resource "google_pubsub_topic_iam_member" "dlq_publisher" {
  project    = var.project_id
  topic      = google_pubsub_topic.dead_letter.name
  role       = "roles/pubsub.publisher"
  member     = "serviceAccount:service-${data.google_project.current.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
  depends_on = [google_pubsub_subscription.main]
}

resource "google_pubsub_subscription_iam_member" "dlq_subscriber" {
  project      = var.project_id
  subscription = google_pubsub_subscription.main.name
  role         = "roles/pubsub.subscriber"
  member       = "serviceAccount:service-${data.google_project.current.number}@gcp-sa-pubsub.iam.gserviceaccount.com"
  depends_on   = [google_pubsub_subscription.main]
}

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

resource "google_artifact_registry_repository" "catalog" {
  location      = var.gcp_region
  repository_id = "{{repository_id}}"
  description   = "Baseline Docker container catalog repository"
  format        = "DOCKER"
  mode          = "STANDARD_REPOSITORY"
}

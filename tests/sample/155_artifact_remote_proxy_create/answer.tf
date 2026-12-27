variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "artifactregistry" {
  project                    = var.project_id
  service                    = "artifactregistry.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_artifact_registry_repository" "main" {
  project       = var.project_id
  location      = var.gcp_region
  repository_id = "{{repository_id}}"
  description   = "Docker Hub remote pull-through proxy repository"
  format        = "DOCKER"
  mode          = "REMOTE_REPOSITORY"

  remote_repository_config {
    description = "Docker Hub public upstream proxy"
    docker_repository {
      public_repository = "DOCKER_HUB"
    }
  }

  depends_on = [google_project_service.artifactregistry]
}

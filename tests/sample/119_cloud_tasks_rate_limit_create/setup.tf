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

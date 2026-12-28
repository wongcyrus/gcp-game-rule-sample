variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_compute_network" "main" {
  name                    = "{{vpc_name}}"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "main" {
  name                     = "{{subnet_name}}"
  ip_cidr_range            = "10.40.1.0/24"
  region                   = var.gcp_region
  network                  = google_compute_network.main.id
  private_ip_google_access = true

  log_config {
    aggregation_interval = "INTERVAL_1_MIN"
    flow_sampling        = 0.75
    metadata             = "INCLUDE_ALL_METADATA"
  }
}

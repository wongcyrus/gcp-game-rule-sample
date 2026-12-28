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
  ip_cidr_range            = "10.20.1.0/24"
  region                   = var.gcp_region
  network                  = google_compute_network.main.id
  private_ip_google_access = true
}

resource "google_compute_firewall" "allow_app" {
  name      = "{{allow_fw_name}}"
  network   = google_compute_network.main.name
  direction = "INGRESS"
  priority  = 1200

  allow {
    protocol = "tcp"
    ports    = ["8080", "8443"]
  }

  source_ranges = ["10.20.0.0/16"]
  target_tags   = ["app-server"]
}

resource "google_compute_firewall" "deny_internal" {
  name      = "{{deny_fw_name}}"
  network   = google_compute_network.main.name
  direction = "INGRESS"
  priority  = 1000

  deny {
    protocol = "all"
  }

  source_ranges = ["10.20.0.0/16"]
}

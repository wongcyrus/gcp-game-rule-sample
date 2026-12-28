variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_logging_project_exclusion" "main" {
  name        = "{{exclusion_name}}"
  project     = var.project_id
  description = "Suppress noisy HTTP 200 health checks and low-severity informational logs while retaining warnings and errors"
  filter      = "(httpRequest.status = 200 AND httpRequest.requestUrl : \"/healthz\") OR severity < WARNING"
  disabled    = false
}

variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_logging_project_exclusion" "main" {
  name        = "{{exclusion_name}}"
  project     = var.project_id
  description = "Overly broad exclusion filter that drops error telemetry"
  filter      = "(httpRequest.status = 200 AND httpRequest.requestUrl : \"/healthz\") OR severity <= ERROR"
  disabled    = false
}

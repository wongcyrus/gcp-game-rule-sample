variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_project_service" "monitoring" {
  project                    = var.project_id
  service                    = "monitoring.googleapis.com"
  disable_on_destroy         = false
  disable_dependent_services = false
}

resource "google_monitoring_alert_policy" "main" {
  project      = var.project_id
  display_name = "{{policy_display_name}}"
  combiner     = "OR"
  enabled      = true

  conditions {
    display_name = "{{condition_display_name}}"

    condition_threshold {
      filter          = "resource.type = \"gce_instance\" AND metric.type = \"compute.googleapis.com/instance/cpu/utilization\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 0.8

      aggregations {
        alignment_period     = "60s"
        per_series_aligner   = "ALIGN_MEAN"
        cross_series_reducer = "REDUCE_MEAN"
      }

      trigger {
        count = 1
      }
    }
  }

  documentation {
    content   = "Runbook: Investigate Compute Engine CPU utilization exceeding 80% for 5 minutes. Inspect top processes, review recent deployments, and evaluate autoscaling or machine type rightsizing."
    mime_type = "text/markdown"
  }

  user_labels = {
    managed_by = "gcp-game"
    task       = "monitoring-alert"
  }

  depends_on = [google_project_service.monitoring]
}

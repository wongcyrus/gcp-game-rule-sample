variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_workflows_workflow" "main" {
  name                = "{{workflow_name}}"
  region              = var.gcp_region
  description         = "Workflow without try/except HTTP error handling"
  deletion_protection = false
  source_contents     = <<-EOT
    main:
      params: [args]
      steps:
        - init:
            assign:
              - target_url: "https://www.googleapis.com/oauth2/v3/tokeninfo"
        - check_custom_url:
            switch:
              - condition: $${args != null and "url" in args}
                assign:
                  - target_url: $${args.url}
        - http_request:
            call: http.get
            args:
              url: $${target_url}
              timeout: 10
            result: api_response
        - return_success:
            return:
              status: "ok"
              code: $${api_response.code}
  EOT
}

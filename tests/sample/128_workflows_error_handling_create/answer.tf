variable "project_id" {}
variable "gcp_region" {}

provider "google" {
  project = var.project_id
  region  = var.gcp_region
}

resource "google_workflows_workflow" "main" {
  name                = "{{workflow_name}}"
  region              = var.gcp_region
  description         = "Resilient HTTP workflow with try/retry/except error handling"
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
        - fetch_endpoint:
            try:
              steps:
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
            retry:
              predicate: $${http.default_retry_predicate}
              max_retries: 2
              backoff:
                initial_delay: 1
                max_delay: 4
                multiplier: 2
            except:
              as: e
              steps:
                - return_failure:
                    return:
                      status: "failed"
                      error_code: $${default(map.get(e, "code"), 0)}
                      message: $${default(map.get(e, "message"), "HTTP request failed")}
  EOT
}

# Cloud Workflows HTTP Error Handling

## Overview
In this task, you will create a Google Cloud Workflow named `{{workflow_name}}` in region `{{gcp_region}}` of project `{{project_id}}`. You will write a YAML workflow definition that executes an HTTP `GET` request inside a `try` / `retry` / `except` block so transient errors are retried with exponential backoff and non-2xx HTTP responses return a clean, structured failure payload instead of crashing the execution.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Cloud Workflows in the Google Cloud Console**
   - Sign in to the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**), search for **Workflows** in the top search bar, and select **Workflows**.

2. **Define the Workflow Metadata**
   - Click **Create**.
   - In **Workflow name**, enter `{{workflow_name}}`.
   - Under **Region**, select `{{gcp_region}}`.
   - Under **Service account**, leave the default Compute Engine service account selected (or choose an active project service account).
   - Click **Next** to open the workflow YAML editor.

3. **Author the Resilient HTTP Workflow Definition**
   - Replace the starter YAML in the **Workflow definition** editor with the following YAML that accepts `args.url`, retries transient errors with `http.default_retry_predicate`, and catches non-2xx errors in `except`:
     ```yaml
     main:
       params: [args]
       steps:
         - init:
             assign:
               - target_url: "https://www.googleapis.com/oauth2/v3/tokeninfo"
         - check_custom_url:
             switch:
               - condition: ${args != null and "url" in args}
                 assign:
                   - target_url: ${args.url}
         - fetch_endpoint:
             try:
               steps:
                 - http_request:
                     call: http.get
                     args:
                       url: ${target_url}
                       timeout: 10
                     result: api_response
                 - return_success:
                     return:
                       status: "ok"
                       code: ${api_response.code}
             retry:
               predicate: ${http.default_retry_predicate}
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
                       error_code: ${default(map.get(e, "code"), 0)}
                       message: ${default(map.get(e, "message"), "HTTP request failed")}
     ```
   - Click **Deploy** to save and activate the workflow.

## Verify Before Submitting

1. **Check Workflow Status**
   - On the **Workflows** list page, confirm `{{workflow_name}}` appears in region `{{gcp_region}}` with status **Active**.

2. **Test the 2xx Success Path**
   - Open workflow `{{workflow_name}}` and click **Execute** (or open the **Executions** tab and click **Execute**).
   - In the **Input** JSON box, enter:
     ```json
     {"url": "https://www.googleapis.com/oauth2/v3/certs"}
     ```
   - Click **Execute** and confirm the execution completes with state **Succeeded** and output `{"code": 200, "status": "ok"}`.

3. **Test the Non-2xx Error Handling Path**
   - Click **Execute** again and enter:
     ```json
     {"url": "https://www.googleapis.com/oauth2/v3/tokeninfo"}
     ```
   - Click **Execute** and confirm the execution still finishes with state **Succeeded** (not **Failed**) and returns a structured JSON output with `"status": "failed"`, `"error_code": 400`, and a `"message"` string.

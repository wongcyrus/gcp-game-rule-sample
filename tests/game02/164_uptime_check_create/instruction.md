# Cloud Monitoring Synthetic HTTP Uptime Check

## Overview
In this exercise, you will create a new Cloud Monitoring synthetic HTTPS uptime check named `{{uptime_check_name}}` in project `{{project_id}}`. The uptime check will probe `https://example.com/` every 1 minute, enforce a 10-second response timeout, validate the TLS certificate, and verify that the response body contains `"Example Domain"`.

## Step-by-Step Guide (Google Cloud Console)

1. **Open Cloud Monitoring Uptime Checks**
   - Sign in to the Google Cloud Console and verify that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **Monitoring** > **Uptime checks** (or search for **Uptime checks** in the top search bar).
   - Click **+ Create Uptime Check** at the top of the page.

2. **Configure the Target Endpoint and Polling Frequency**
   - In the **Target** step:
     - **Protocol**: Select **HTTPS**.
     - **Resource Type**: Select **URL**.
     - **Hostname**: Enter `example.com`.
     - **Path**: Leave as `/` (or enter `/`).
     - **Check Frequency**: Select **1 minute** (`60s`).
   - Click **Continue** to move to the next step.

3. **Configure Response Validation and Content Matching**
   - In the **Response Validation** step:
     - **Request Method**: Select **GET**.
     - **Port**: Confirm it is set to `443` (default for HTTPS).
     - **SSL Certificate Validation**: Ensure **Validate SSL certificate** is checked/enabled.
     - **Response Timeout**: Set to `10` seconds (`10s`).
     - **Accepted response status codes** (under **More options** or response status settings, if shown): Ensure **2xx** status class is accepted.
     - Enable **Content Matching** (toggle **Check content** on):
       - **Response Content Match Type**: Select **Contains**.
       - **Response Content**: Enter `Example Domain`.
   - Click **Continue**.

4. **Review Alerting and Save the Uptime Check**
   - In the **Alert & Notification** step, leave **Create an alert** toggled **Off** for this exercise, and click **Continue**.
   - In the **Summary** (or **Title**) section:
     - **Title**: Enter `{{uptime_check_name}}`.
   - Click **Create** to provision the uptime check.

## Verify Before Submitting

1. **Inspect the Created Uptime Check**
   - On the **Monitoring** > **Uptime checks** page, locate `{{uptime_check_name}}` in the list and click its name to open the details view.
   - Confirm the target shows `https://example.com/` on port `443` with SSL validation enabled and HTTP `GET`.

2. **Confirm Frequency, Timeout, and Content Matcher**
   - Check the configuration summary on `{{uptime_check_name}}` and verify:
     - **Period / Check frequency** is `1 minute` (`60s`).
     - **Timeout** is `10s`.
     - **Content matcher** checks that the response **Contains** `Example Domain`.

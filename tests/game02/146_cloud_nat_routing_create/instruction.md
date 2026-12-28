# Cloud NAT Gateway Private Routing

## Overview
In this task, you will build a private outbound routing architecture in project `{{project_id}}` (region `{{gcp_region}}`). You will create a custom-mode VPC network named `{{vpc_name}}`, add a private subnet named `{{subnet_name}}` with Private Google Access enabled, deploy a regional Cloud Router named `{{router_name}}`, and provision a Cloud NAT gateway named `{{nat_name}}` with automatic IP allocation mapped specifically to `{{subnet_name}}`. This allows private workloads without external IP addresses to initiate outbound internet connections securely while remaining unreachable from unsolicited public inbound traffic.

## Step-by-Step Guide (Google Cloud Console)

1. **Create the Custom VPC Network and Private Subnet**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **VPC network** > **VPC networks** (or search for **VPC networks** in the top search bar).
   - Click **Create VPC network**.
   - Set **Name** to `{{vpc_name}}`.
   - Under **Subnet creation mode**, select **Custom**.
   - In the **New subnet** panel, configure:
     - **Name**: `{{subnet_name}}`
     - **Region**: `{{gcp_region}}`
     - **IP stack type**: **IPv4 (single-stack)**
     - **IPv4 range**: `10.30.1.0/24`
     - **Private Google Access**: **On**
     - Click **Done**.
   - Click **Create** and wait for `{{vpc_name}}` and `{{subnet_name}}` to finish provisioning.

2. **Create the Regional Cloud Router**
   - Open the navigation menu (**☰**) and go to **Network connectivity** > **Cloud Routers** (or search for **Cloud Routers** in the top search bar).
   - Click **Create router** and configure:
     - **Name**: `{{router_name}}`
     - **Network**: `{{vpc_name}}`
     - **Region**: `{{gcp_region}}`
   - Leave the default **BGP** settings as is (Cloud NAT uses the Cloud Router as a control-plane anchor and does not require BGP peer sessions).
   - Click **Create** and wait for `{{router_name}}` to appear in the list.

3. **Create the Cloud NAT Gateway with Automatic IP Allocation**
   - Open the navigation menu (**☰**) and go to **Network services** > **Cloud NAT** (or search for **Cloud NAT** in the top search bar).
   - Click **Create Cloud NAT gateway** (or **Get started** if no NAT gateways exist yet in the project).
   - Configure the gateway details:
     - **Gateway name**: `{{nat_name}}`
     - **NAT type**: **Public**
     - **Network**: `{{vpc_name}}`
     - **Region**: `{{gcp_region}}`
     - **Cloud Router**: Select `{{router_name}}`
   - Under **Cloud NAT IP addresses**, select **Automatic (recommended)**.
   - Under **Source endpoint type**, keep **VM instances, GKE nodes, Serverless** selected.
   - Under **NAT mapping** > **Source (custom/all)**, select **Custom**:
     - Click **Add a subnet** (or select the subnet row), choose **Subnetwork** `{{subnet_name}}`, and set **Subnetwork IP ranges** to **Primary and secondary IP ranges**.
   - Click **Create** and wait for the NAT gateway status to show **Running**.

## Verify Before Submitting

1. **Inspect the VPC Network and Private Subnet**
   - Go to **VPC network** > **VPC networks**, click `{{vpc_name}}`, and open the **Subnets** tab.
   - Confirm **Mode** is **Custom**, and verify `{{subnet_name}}` is in `{{gcp_region}}` with **Internal IPv4 range** `10.30.1.0/24` and **Private Google Access** set to **On**.

2. **Verify the Cloud Router and Cloud NAT Gateway**
   - Go to **Network services** > **Cloud NAT** and click `{{nat_name}}`.
   - Confirm:
     - **Region**: `{{gcp_region}}`
     - **VPC network**: `{{vpc_name}}`
     - **Cloud Router**: `{{router_name}}`
     - **Cloud NAT IP addresses**: **Automatic** (`AUTO_ONLY`)
     - **Source subnetworks**: Mapped specifically to `{{subnet_name}}` with **Primary and secondary IP ranges** (`ALL_IP_RANGES`)
     - **Status**: **Running**

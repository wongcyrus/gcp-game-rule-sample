# VPC Firewall Rule Priority Precedence

## Overview
In this task, you will provision a custom-mode VPC network named `{{vpc_name}}` with a single subnet named `{{subnet_name}}` in `{{gcp_region}}`, and configure two layered ingress firewall rules. Because Google Cloud evaluates firewall rules in ascending numeric priority order (lower numbers take precedence), setting the allow rule `{{allow_fw_name}}` to priority `500` ensures that TCP ports `8080` and `8443` to `app-server` instances are permitted before the explicit internal deny rule `{{deny_fw_name}}` at priority `1000` blocks all other traffic from `10.20.0.0/16`.

## Step-by-Step Guide (Google Cloud Console)

1. **Open VPC Networks in the Google Cloud Console**
   - Sign in to the Google Cloud Console and confirm that project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **VPC network** > **VPC networks** (or search for **VPC networks** in the top search bar).

2. **Create the Custom VPC Network and Subnet**
   - Click **Create VPC network**.
   - Set **Name** to `{{vpc_name}}`.
   - Under **Subnet creation mode**, select **Custom**.
   - In the **New subnet** section, configure:
     - **Name**: `{{subnet_name}}`
     - **Region**: `{{gcp_region}}`
     - **IP stack type**: **IPv4 (single-stack)**
     - **IPv4 range**: `10.20.1.0/24`
     - **Private Google Access**: **On**
     - Click **Done**.
   - Under **Firewall rules**, leave all default checkboxes unselected so you can define explicit priority-ordered rules.
   - Click **Create** and wait for `{{vpc_name}}` to finish provisioning.

3. **Create the High-Precedence Allow Firewall Rule**
   - In the left-hand **VPC network** menu, click **Firewall** (or click `{{vpc_name}}` and open the **Firewalls** tab).
   - Click **Create firewall rule** and configure:
     - **Name**: `{{allow_fw_name}}`
     - **Network**: `{{vpc_name}}`
     - **Priority**: `500`
     - **Direction of traffic**: **Ingress**
     - **Action on match**: **Allow**
     - **Targets**: **Specified target tags**
     - **Target tags**: `app-server`
     - **Source filter**: **IPv4 ranges**
     - **Source IPv4 ranges**: `10.20.0.0/16`
     - **Protocols and ports**: Select **Specified protocols and ports**, check **TCP**, and enter `8080, 8443`
   - Click **Create**.

4. **Create the Lower-Precedence Internal Deny Firewall Rule**
   - Click **Create firewall rule** again and configure:
     - **Name**: `{{deny_fw_name}}`
     - **Network**: `{{vpc_name}}`
     - **Priority**: `1000`
     - **Direction of traffic**: **Ingress**
     - **Action on match**: **Deny**
     - **Targets**: **All instances in the network**
     - **Source filter**: **IPv4 ranges**
     - **Source IPv4 ranges**: `10.20.0.0/16`
     - **Protocols and ports**: **Deny all**
   - Click **Create**.

## Verify Before Submitting

1. **Inspect the Custom VPC and Subnet**
   - In **VPC network** > **VPC networks**, click `{{vpc_name}}` and open the **Subnets** tab.
   - Confirm that **Mode** is **Custom**, and that `{{subnet_name}}` is listed in `{{gcp_region}}` with **Internal IPv4 range** `10.20.1.0/24` and **Private Google Access** set to **On**.

2. **Verify Firewall Priority Precedence**
   - Open the **Firewalls** tab inside `{{vpc_name}}` and confirm both rules are enabled (`INGRESS`, source `10.20.0.0/16`):
     - `{{allow_fw_name}}`: Priority `500`, Action **Allow**, Protocols/ports `tcp:8080, tcp:8443`, Target tags `app-server`
     - `{{deny_fw_name}}`: Priority `1000`, Action **Deny**, Protocols/ports `all`, Targets **Apply to all**
   - Confirm that `{{allow_fw_name}}` has a lower priority integer (`500`) than `{{deny_fw_name}}` (`1000`) so it is evaluated first and not shadowed.

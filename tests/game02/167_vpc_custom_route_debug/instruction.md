# Troubleshoot VPC Custom Route Next-Hop Outage

## Diagnosis
In project `{{project_id}}`, custom VPC `{{vpc_name}}` already has subnet `{{subnet_name}}` (`10.30.1.0/24` in `{{gcp_region}}`) and egress firewall rule `{{firewall_name}}` allowing TCP port `443` to `0.0.0.0/0` for `egress-app` instances. However, custom static route `{{route_name}}` has priority `500`—which overrides the system-generated default internet route at priority `1000`—and directs `0.0.0.0/0` traffic for `egress-app` instances to a non-existent next-hop IP address (`10.30.1.99`). Because Google Cloud static routes are immutable and cannot be edited in place, you must delete the broken route `{{route_name}}` and recreate it with the **Default internet gateway** as its next hop.

## Step-by-Step Guide (Google Cloud Console)

1. **Inspect the VPC, Subnet, and Egress Firewall Rule**
   - Open the Google Cloud Console and confirm project `{{project_id}}` is selected in the top project switcher.
   - Open the navigation menu (**☰**) and go to **VPC network** > **VPC networks**.
   - Click `{{vpc_name}}`:
     - On the **Subnets** tab, confirm `{{subnet_name}}` exists in `{{gcp_region}}` with **Internal IPv4 range** `10.30.1.0/24`.
     - On the **Firewalls** tab, confirm `{{firewall_name}}` is enabled (`Egress`, **Allow**, TCP `443`, destination `0.0.0.0/0`, target tags `egress-app`).

2. **Diagnose the Broken Custom Static Route**
   - Inside `{{vpc_name}}`, open the **Routes** tab (or navigate to **VPC network** > **Routes** and filter by network `{{vpc_name}}`).
   - Locate custom route `{{route_name}}` and click its name to inspect its details.
   - Observe the misconfiguration:
     - **Destination IPv4 range**: `0.0.0.0/0`
     - **Priority**: `500` (takes precedence over the VPC's default route at priority `1000`)
     - **Instance tags**: `egress-app`
     - **Next hop**: IP address `10.30.1.99` (unreachable virtual appliance IP causing an egress blackhole)

3. **Delete the Misconfigured Route**
   - On the route details page for `{{route_name}}`, click **Delete** in the top action bar.
   - Confirm deletion and wait a few seconds for the operation to complete.

4. **Recreate the Route Pointing to the Default Internet Gateway**
   - Go to **VPC network** > **Routes** and click **Create route**.
   - Configure the route fields as follows:
     - **Name**: `{{route_name}}`
     - **Network**: `{{vpc_name}}`
     - **Destination IPv4 range**: `0.0.0.0/0`
     - **Priority**: `500`
     - **Instance tags**: `egress-app`
     - **Next hop**: Select **Default internet gateway**
   - Click **Create** and wait for `{{route_name}}` to finish provisioning.

## Verify Before Submitting

1. **Confirm Route Resolution in the VPC Routes Tab**
   - Open **VPC network** > **VPC networks**, click `{{vpc_name}}`, and select the **Routes** tab.
   - Verify that `{{route_name}}` is listed with:
     - **Destination IP range**: `0.0.0.0/0`
     - **Priority**: `500`
     - **Instance tags**: `egress-app`
     - **Next hop**: **Default internet gateway**
   - Confirm that no other custom route on `{{vpc_name}}` for `0.0.0.0/0` at priority `500` or lower points to `10.30.1.99`.

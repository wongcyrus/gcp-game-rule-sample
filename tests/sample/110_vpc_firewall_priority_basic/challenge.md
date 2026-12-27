# VPC Firewall Rule Priority Precedence

## Scenario
Your networking team is setting up an isolated custom VPC network in project `{{project_id}}` (region `{{gcp_region}}`) for internal application workloads. You must provision the VPC network and subnet, then configure layered ingress firewall rules using explicit numeric priorities and network tags so that application traffic on ports `8080` and `8443` is permitted while all other internal VPC ingress traffic is explicitly denied.

## Requirements
1. Create a **custom-mode** VPC network named `{{vpc_name}}` (`auto_create_subnetworks` disabled).
2. Create a single subnet named `{{subnet_name}}` inside `{{vpc_name}}` in region `{{gcp_region}}` with:
   - IPv4 CIDR range: `10.20.1.0/24`
   - **Private Google Access**: Enabled (`true`)
3. Create an **ingress** allow firewall rule named `{{allow_fw_name}}` on `{{vpc_name}}` with:
   - **Priority**: `500`
   - **Action**: Allow
   - **Protocols and ports**: TCP ports `8080` and `8443`
   - **Source IPv4 ranges**: `10.20.0.0/16`
   - **Target tags**: `app-server`
4. Create an **ingress** deny firewall rule named `{{deny_fw_name}}` on `{{vpc_name}}` with:
   - **Priority**: `1000`
   - **Action**: Deny
   - **Protocols and ports**: `all`
   - **Source IPv4 ranges**: `10.20.0.0/16`
   - **Targets**: All instances in the network

## Success Criteria
- Custom VPC `{{vpc_name}}` exists with automatic subnet creation disabled.
- Subnet `{{subnet_name}}` exists in `{{gcp_region}}` attached to `{{vpc_name}}` with CIDR `10.20.1.0/24` and Private Google Access enabled.
- Firewall rule `{{allow_fw_name}}` (`INGRESS`, priority `500`) permits TCP `8080` and `8443` from `10.20.0.0/16` to instances tagged `app-server`, with higher precedence than `{{deny_fw_name}}`.
- Firewall rule `{{deny_fw_name}}` (`INGRESS`, priority `1000`) explicitly denies `all` protocols from `10.20.0.0/16`.

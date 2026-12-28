# Cloud NAT Gateway Private Routing

## Scenario
Your platform team is deploying private workloads in project `{{project_id}}` (region `{{gcp_region}}`) that must reach external package repositories and third-party APIs without receiving public external IP addresses or exposing inbound internet access. You must provision an isolated custom-mode VPC network, a private subnet with Private Google Access enabled, a regional Cloud Router, and a Cloud NAT gateway scoped to that private subnet with automatic NAT IP allocation.

## Requirements
1. Create a **custom-mode** VPC network named `{{vpc_name}}` (`auto_create_subnetworks` disabled).
2. Create a private subnet named `{{subnet_name}}` inside `{{vpc_name}}` in region `{{gcp_region}}` with:
   - IPv4 CIDR range: `10.30.1.0/24`
   - **Private Google Access**: Enabled (`true`)
3. Create a regional **Cloud Router** named `{{router_name}}` in region `{{gcp_region}}` attached to `{{vpc_name}}`.
4. Create a **Cloud NAT** gateway named `{{nat_name}}` attached to `{{router_name}}` in region `{{gcp_region}}` with:
   - **Cloud NAT IP allocation**: Automatic (`AUTO_ONLY`)
   - **Source subnetwork mapping**: Custom (`LIST_OF_SUBNETWORKS`), explicitly mapped to `{{subnet_name}}` for all IP ranges (`ALL_IP_RANGES`)

## Success Criteria
- Custom VPC `{{vpc_name}}` exists with automatic subnet creation disabled.
- Subnet `{{subnet_name}}` exists in `{{gcp_region}}` attached to `{{vpc_name}}` with CIDR `10.30.1.0/24` and Private Google Access enabled.
- Cloud Router `{{router_name}}` exists in `{{gcp_region}}` attached to `{{vpc_name}}`.
- Cloud NAT gateway `{{nat_name}}` is configured on `{{router_name}}` with automatic IP allocation (`AUTO_ONLY`) and source subnetwork mapping (`LIST_OF_SUBNETWORKS`) targeting `{{subnet_name}}` (`ALL_IP_RANGES`).

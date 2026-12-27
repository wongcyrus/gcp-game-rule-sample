# Troubleshoot VPC Custom Route Next-Hop Outage

## Scenario
Application instances tagged `egress-app` inside subnet `{{subnet_name}}` (`10.30.1.0/24` in region `{{gcp_region}}`) of custom VPC `{{vpc_name}}` in project `{{project_id}}` are experiencing a complete outbound internet connectivity outage. Although egress firewall rule `{{firewall_name}}` already permits outbound TCP `443` traffic to `0.0.0.0/0`, outbound requests from `egress-app` workloads fail to leave the VPC.

## Requirements
1. Diagnose the routing table configuration on custom VPC `{{vpc_name}}` (while preserving subnet `{{subnet_name}}` and egress firewall rule `{{firewall_name}}`).
2. Identify why custom static route `{{route_name}}` is dropping or misdirecting outbound `0.0.0.0/0` traffic for `egress-app` instances.
3. Restore valid internet egress routing for `{{route_name}}` on VPC `{{vpc_name}}` with:
   - **Destination IPv4 range**: `0.0.0.0/0`
   - **Priority**: `500` (higher precedence than the system default internet route at priority `1000`)
   - **Instance tags**: `egress-app`
   - **Next hop**: **Default internet gateway** (`default-internet-gateway`)

## Success Criteria
- Custom VPC `{{vpc_name}}` (`auto_create_subnetworks` disabled), subnet `{{subnet_name}}` (`10.30.1.0/24` in `{{gcp_region}}`), and egress firewall rule `{{firewall_name}}` remain intact.
- Custom static route `{{route_name}}` on `{{vpc_name}}` routes `0.0.0.0/0` at priority `500` for instances tagged `egress-app` directly to the **Default internet gateway**, with no stale IP next-hop configured.

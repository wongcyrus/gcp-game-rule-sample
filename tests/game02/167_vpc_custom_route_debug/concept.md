# Google Cloud VPC Custom Static Routes and Next-Hop Resolution

## Overview of VPC Routing
Every Google Cloud Virtual Private Cloud (VPC) network contains a distributed virtual router that directs packets from VM instances to destinations inside or outside the VPC. Unlike traditional on-premises routers, VPC route tables are defined globally at the network level and enforced by the underlying software-defined networking (SDN) fabric on each host.

Google Cloud VPC routes fall into two broad categories:
- **System-generated routes**:
  - **Default route (`0.0.0.0/0`)**: Created automatically with every new VPC at priority `1000` pointing to the **Default internet gateway** (`default-internet-gateway`).
  - **Subnet routes**: Automatically created and maintained for each subnet's primary and secondary IPv4 ranges so instances within the VPC can communicate across subnets without manual configuration.
- **Custom static routes**: Administrator-defined routes used to override default routing behavior, steer specific traffic through network virtual appliances (NVAs), or restore selective internet egress when default routes have been replaced or shadowed.

## Next-Hop Types for Custom Static Routes
When defining a custom static route, you specify **where** matching packets should be forwarded by choosing a single next-hop type:

1. **Default internet gateway (`default-internet-gateway`)**: Routes traffic directly to Google Cloud's internet gateway (required for instances with external IP addresses or Cloud NAT egress).
2. **Next-hop IP address**: Routes traffic to a specific internal IPv4 address located within one of the VPC's subnets (commonly used for a network firewall or NAT appliance). If no healthy instance owns that IP address, traffic matching the route is silently dropped (blackholed).
3. **Next-hop VM instance**: Routes traffic to a designated Compute Engine VM by instance name and zone.
4. **Next-hop Internal passthrough Network Load Balancer**: Routes traffic to a load balancer forwarding rule for high-availability appliance architectures.
5. **Next-hop Cloud VPN tunnel**: Routes traffic over a Classic VPN tunnel to an on-premises network.

## Route Selection and Priority Order
When a packet leaves a VM instance, the VPC evaluates applicable routes using a deterministic two-step algorithm:

1. **Longest Prefix Match (Most Specific Destination)**:
   A route with a narrower CIDR range (for example, `10.30.1.0/24`) always takes precedence over a broader CIDR range (such as `10.30.0.0/16` or `0.0.0.0/0`), regardless of priority numbers.
2. **Lowest Numeric Priority**:
   Among routes with the exact same destination CIDR and matching instance tags, Google Cloud selects the route with the **lowest integer priority** (valid range `0` through `65535`). For example, a custom static route for `0.0.0.0/0` at priority `500` overrides the system-generated default internet route at priority `1000`. Conversely, a custom route for `0.0.0.0/0` at priority `1500` is shadowed by the system default route at priority `1000` and will never be chosen for untagged traffic unless the system route is removed.

### Instance Tag Scoping
Custom static routes can optionally include **instance tags**. A tagged route applies *only* to VM instances that carry at least one matching network tag, leaving untagged instances unaffected so they continue using the VPC's standard routing table.

## Troubleshooting Egress Outages
When outbound connectivity fails in a custom VPC, verify both the **control-plane firewall** and the **effective routing table**:
1. **Check Egress Firewall Rules**: Confirm an `EGRESS` allow rule permits the required protocol, port, and destination CIDR for the source instance's network tags.
2. **Inspect Custom Static Routes**: Look for `0.0.0.0/0` (or specific destination) routes with a priority numerically lower than `1000` (`priority < 1000`) whose instance tags match the affected workloads.
3. **Validate the Next Hop**: Ensure the next hop points to an active, healthy target (such as `default-internet-gateway` for direct internet egress, or a verified running appliance IP).
4. **Replace Immutable Routes**: Because Google Cloud static route specifications cannot be modified in place after creation, fixing an invalid next hop or wrong priority requires deleting the misconfigured route and creating a replacement route with the correct parameters.

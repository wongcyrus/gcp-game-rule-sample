# Google Cloud NAT and Cloud Router Concepts

## Overview
**Cloud NAT** (Network Address Translation) is Google Cloud's distributed, software-defined managed NAT service. It allows virtual machine instances, GKE nodes, and serverless VPC workloads without external (public) IP addresses to initiate outbound connections to the internet and receive corresponding return traffic—while preventing unsolicited inbound connections from the public internet.

## How Cloud NAT Works in a VPC
Unlike traditional hardware NAT appliances that act as single-point-of-failure inline proxies, Cloud NAT operates directly on the Andromeda virtual network software stack at each compute host:

1. **Control-Plane Anchor (Cloud Router)**: Every Cloud NAT gateway is associated with a regional **Cloud Router** in a specific VPC network and region. Cloud NAT does not actually route packets through the Cloud Router or require BGP sessions; rather, the Cloud Router serves as the regional control-plane object that holds NAT configuration and distributes port-mapping rules to the hosts running your VMs.
2. **Data-Plane Translation**: When a private VM sends an outbound packet toward the internet (matching the VPC default internet gateway route `0.0.0.0/0`), the local Andromeda data plane rewrites the source private IP and port to an allocated external NAT IP and ephemeral port before egress. Return packets for that established flow are translated back to the VM's private IP.
3. **Regional Scope**: Both the Cloud Router and Cloud NAT gateway are regional resources. A single Cloud NAT gateway only serves subnets located in the same region and VPC network.

## Automatic vs. Manual NAT IP Allocation
- **Automatic (`AUTO_ONLY`)**: Google Cloud automatically allocates and scales regional external IP addresses as outbound traffic and port-reservation demands grow. This is the recommended mode for general outbound internet access when external partners do not require an IP allowlist.
- **Manual (`MANUAL_ONLY`)**: You reserve and assign specific static regional external IP addresses to the NAT gateway. Use this mode only when external third-party APIs or partner firewalls require deterministic egress IP allowlisting.

## Subnetwork Scoping and Private Google Access
- **Subnetwork Mapping**: You can configure Cloud NAT for all subnets in a region (`ALL_SUBNETWORKS_ALL_IP_RANGES`) or restrict translation to specific subnets (`LIST_OF_SUBNETWORKS`) and specific IP ranges (primary range only vs. primary and secondary alias IP ranges). Scoping Cloud NAT strictly to designated private subnets follows the principle of least privilege by preventing unintended internet egress from isolated subnets.
- **Private Google Access vs. Cloud NAT**: Enabling **Private Google Access** on a subnet allows private VMs to reach Google APIs and services (`googleapis.com`) over Google's internal network without consuming NAT ports or sending traffic over the public internet. Combining Private Google Access with Cloud NAT keeps Google-bound traffic internal while giving private workloads controlled outbound access to external internet endpoints.

## Best Practices
- **Disable Auto-Created Subnets**: Always use custom-mode VPCs with non-overlapping CIDR blocks so you control exactly which subnets exist and which ones receive NAT egress.
- **Scope NAT to Specific Subnets**: Use custom subnetwork mapping (`LIST_OF_SUBNETWORKS`) in multi-tier VPCs so only subnets that genuinely need outbound internet connectivity are translated.
- **Monitor Port Exhaustion**: For workloads that open many concurrent connections to the same destination IP and port, enable dynamic port allocation or Cloud NAT error logging (`ERRORS_ONLY`) to detect dropped packets early.

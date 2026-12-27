# VPC Subnet Flow Logs Configuration

Your security and network operations teams need detailed telemetry for workloads deployed in a new isolated environment. Provision a custom-mode VPC network with a regional subnet that enables Private Google Access and captures comprehensive VPC Flow Logs at a tuned aggregation interval and sampling rate.

## Target Specifications

| Resource | Property | Required Value |
| :--- | :--- | :--- |
| **VPC Network** | Name | `{{vpc_name}}` |
| | Subnet creation mode | Custom (auto-created subnets disabled) |
| **Subnet** | Name | `{{subnet_name}}` |
| | Region | `{{gcp_region}}` |
| | IPv4 CIDR range | `10.40.1.0/24` |
| | Private Google Access | Enabled (`On`) |
| **VPC Flow Logs** | Status | Enabled (`On`) |
| | Aggregation interval | `1 min` (`INTERVAL_1_MIN`) |
| | Sample rate | `75%` (`0.75`) |
| | Metadata | Include all metadata (`INCLUDE_ALL_METADATA`) |

## Success Criteria

- Custom-mode VPC network `{{vpc_name}}` exists with automatic subnet creation disabled.
- Subnet `{{subnet_name}}` exists in VPC `{{vpc_name}}` in region `{{gcp_region}}` with CIDR `10.40.1.0/24` and Private Google Access enabled.
- VPC Flow Logs are enabled on `{{subnet_name}}` with a 1-minute aggregation interval, a 75% (`0.75`) sampling rate, and all metadata annotations included.

# VPC Subnet Flow Logs Concepts

## What Are VPC Flow Logs?

VPC Flow Logs record a sample of network flows sent from and received by Compute Engine VM instances, including instances used as Google Kubernetes Engine (GKE) nodes. Rather than capturing full packet payloads, flow logs record 5-tuple connection metadata (source IP, destination IP, source port, destination port, and protocol) along with packet/byte counters and rich Google Cloud context.

Flow logs are written to **Cloud Logging**, where they can be inspected in Logs Explorer, routed to **BigQuery** for long-term SQL security analytics, or streamed via **Pub/Sub** to Cloud Run services and external SIEM platforms for real-time anomaly detection.

## Key Configuration Parameters

### Aggregation Interval

VPC Flow Logs aggregate packets belonging to the same 5-tuple connection over a configurable time window before emitting a log record:

- **Short intervals** (`5 sec`, `30 sec`): Provide near-real-time visibility for troubleshooting sudden latency spikes or short-lived bursts, at the cost of higher log volume.
- **Medium to long intervals** (`1 min`, `5 min`, `10 min`, `15 min`): Consolidate recurring traffic into fewer records, reducing ingestion and storage costs while preserving accurate byte and packet totals.

### Sampling Rate

In Google Cloud, VPC Flow Logs perform a two-stage sampling process:

- **Primary sampling** captures a fixed fraction of packets inside the virtualized network stack and cannot be modified.
- **Secondary sampling** (`flow_sampling`, from `0.0` to `1.0`) controls what percentage of the sampled flow entries are actually written to Cloud Logging. For example, `0.75` (75%) retains three-quarters of generated flow log entries, balancing observability fidelity against Cloud Logging ingestion costs. Setting `0.0` stops log emission altogether.

### Metadata Annotations

Metadata annotations enrich each flow record with source and destination context:

- **Include all metadata**: Attaches VM instance names, zones, project IDs, VPC names, GKE cluster/pod details, and geographic location fields. Essential for security investigations and cross-team chargeback.
- **Exclude all metadata**: Emits only core 5-tuple and traffic counters to minimize log size.
- **Custom metadata**: Allows selecting specific fields (such as `src_instance` or `dst_vpc`) to tailor record size to downstream analytics schemas.

### Log Filtering (CEL Expressions)

You can optionally attach a Common Expression Language (CEL) filter expression so only matching flows—for example, traffic targeting specific CIDR blocks or non-internal destinations—are exported to Cloud Logging.

## Best Practices for Network Telemetry

1. **Use Custom-Mode VPCs**: Custom-mode VPC networks avoid overlapping default regional CIDR ranges and let you enable Flow Logs selectively per workload subnet.
2. **Pair with Private Google Access**: Enabling Private Google Access on subnets without external IP addresses allows VMs to reach Google APIs (such as Cloud Storage, Pub/Sub, and Cloud Run internal endpoints) privately while keeping traffic observable through flow logs.
3. **Export Strategically**: Use Cloud Logging sinks to route high-volume VPC Flow Logs to BigQuery partitioned tables or Pub/Sub topics for automated downstream processing, while applying log exclusions if duplicate copies are not needed in the default `_Default` bucket.

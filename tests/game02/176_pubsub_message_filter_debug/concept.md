# Google Cloud Pub/Sub Subscription Message Filtering

## Overview
In event-driven architectures, a single Pub/Sub topic often carries heterogeneous events—such as logs across multiple severity levels, regional transactions, or multi-tenant notifications. Without filtering, every subscriber attached to that topic receives every message and must deserialize and discard irrelevant events in application code, wasting compute and network bandwidth.

**Pub/Sub subscription message filtering** lets you offload selective routing to the Pub/Sub service itself. When a filter expression is attached to a pull or push subscription, Pub/Sub evaluates each message's attributes before delivery:
- **Matching messages** are delivered to subscribers as usual.
- **Non-matching messages** are automatically acknowledged by Pub/Sub and never sent to the subscriber, eliminating client-side filtering overhead and outbound message egress charges for unwanted events.

## How Pub/Sub Filtering Works
1. **Attribute-Based Evaluation Only**: Filters operate strictly on **message attributes** (key-value string pairs attached by the publisher), never on the message payload (`data`).
2. **Case-Sensitive Matching**: Both attribute keys and string values in filter expressions are case-sensitive. For example, `attributes.severity = "CRITICAL"` matches `severity="CRITICAL"` but does **not** match `severity="critical"` or `level="CRITICAL"`.
3. **Supported Syntax**:
   - **Equality / Inequality**: `attributes.severity = "CRITICAL"`, `attributes.env != "dev"`
   - **Boolean Operators**: `AND`, `OR`, `NOT` (or `-` prefix) with parentheses for grouping, e.g. `(attributes.env = "prod" OR attributes.env = "staging") AND NOT attributes.region = "eu"`
   - **Prefix & Presence Checks**: `hasPrefix(attributes.path, "/v2/")` and `attributes:trace_id` (checks whether the `trace_id` key exists)
   - String literals must be enclosed in double quotes (`"`).
4. **Immutability After Creation**: A Pub/Sub subscription's filter expression cannot be updated in place after the subscription is created. Changing a filter requires creating a new subscription (or deleting and recreating the existing subscription ID with the updated filter).

## Common Pitfalls & Best Practices
- **Verify Attribute Keys and Casing**: Misspelled attribute keys (e.g., `level` vs `severity`) or mismatched casing (`"critical"` vs `"CRITICAL"`) cause Pub/Sub to silently auto-acknowledge every message without raising runtime errors.
- **Always Include Filtering Attributes at Publish Time**: If a filter requires `attributes.severity = "CRITICAL"`, messages published without a `severity` attribute will not match and will be automatically discarded by that subscription.
- **Keep an Unfiltered Audit Subscription When Debugging**: During troubleshooting or migrations, attaching a secondary unfiltered subscription (or using topic message retention / seek) helps confirm that publishers are sending the expected attributes.

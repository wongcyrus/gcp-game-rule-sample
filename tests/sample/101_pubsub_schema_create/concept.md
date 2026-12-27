# Data Governance with Google Cloud Pub/Sub Schemas

## Why Enforce Message Contracts?
In event-driven architectures, publishers and subscribers are decoupled in time and space. Without a formal contract, a producer that renames a field, changes a numeric type to a string, or omits a required attribute can silently break downstream consumers, BigQuery ingestion pipelines, or analytics jobs.

**Google Cloud Pub/Sub Schemas** solve this at the messaging layer by acting as a central schema registry and publish-time gatekeeper. When a schema is attached to a topic, Pub/Sub validates every incoming message against the contract before accepting it and assigning a message ID.

## Supported Formats and Encodings
Pub/Sub supports two schema formats:
- **Apache Avro**: JSON-based schema definitions supporting records, primitive types (`string`, `int`, `long`, `double`, `boolean`), arrays, maps, enums, and union types for optional fields.
- **Protocol Buffers (Protobuf)**: Binary-first interface definitions using `.proto` syntax.

When binding a schema to a Pub/Sub topic, you must choose a **message encoding**:
- **JSON encoding**: Messages are published as human-readable UTF-8 JSON objects. Pub/Sub parses the JSON payload and verifies that field names and data types satisfy the schema.
- **Binary encoding**: Messages are serialized using compact Avro or Protobuf binary wire format, reducing payload size and parsing overhead at high throughput.

> **Important**: Encoding is enforced per topic. Sending a JSON payload to a topic configured for `BINARY` encoding—or vice versa—causes publish requests to fail with an `INVALID_ARGUMENT` error.

## Designing Safe Avro Schemas
A minimal Avro record contract specifies:
- `type`: `"record"`
- `name`: A valid identifier for the event type (for example, `"OrderEvent"`)
- `fields`: An ordered list of `{ "name": ..., "type": ... }` entries

Required fields use direct primitive types such as `"string"` or `"double"`, whereas optional/nullable fields use a union such as `["null", "string"]` with a `"default": null`. Choosing explicit types prevents accidental type drift across teams.

## Schema Evolution and Lifecycle Best Practices
1. **Validate Before Binding**: Always validate schema definitions prior to creation so syntax or type errors are caught early.
2. **Use Schema Revisions for Evolution**: As business requirements grow, create new schema revisions rather than breaking existing producers, and verify compatibility (such as adding optional fields with defaults).
3. **Handle Validation Failures in Producers**: Applications should catch `INVALID_ARGUMENT` errors on publish and route malformed payloads to monitoring or quarantine logs rather than retrying indefinitely, because a contract violation will never succeed on retry.
4. **Clean Up Topic References First**: Pub/Sub prevents deleting a schema while any topic still references it; detach or delete dependent topics before removing deprecated schemas.

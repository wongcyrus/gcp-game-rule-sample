# Cloud Storage Bucket Baselines

Google Cloud Storage is an object storage service designed for high durability, availability, and scalability. Every object you upload lives inside a **bucket**, which defines the data's geographic placement, default storage tier, and access-control posture.

## Global Bucket Namespace

Cloud Storage bucket names share a single global namespace across all projects and organizations. Because bucket names cannot be changed after creation and must be globally unique, production teams typically adopt deterministic naming conventions with unique suffixes.

## Location Types and Storage Classes

- **Region vs. Dual-Region vs. Multi-Region**: Choosing a **Region** stores your data redundantly across zones within a single geographic region, minimizing latency and egress charges when compute workloads run in the same region.
- **Standard Storage Class**: **Standard** is the default tier for frequently accessed ("hot") data. It provides high availability with no minimum storage duration or retrieval fees, unlike archival tiers (Nearline, Coldline, Archive).

## Security Baselines

### Uniform Bucket-Level Access (UBLA)

Cloud Storage supports two access control modes:
- **Fine-grained**: Combines IAM policies with legacy object-level Access Control Lists (ACLs), which can lead to fragmented and hard-to-audit permissions.
- **Uniform**: Disables object-level ACLs completely so that all permissions are governed solely through Identity and Access Management (IAM) policies at the bucket or project level. Google Cloud recommends Uniform bucket-level access for consistent security auditing and simpler permission management.

### Public Access Prevention

Public Access Prevention protects buckets from accidental public exposure via `allUsers` or `allAuthenticatedUsers` IAM bindings or legacy ACLs. Setting Public Access Prevention to **Enforced** blocks any attempt to grant public access to the bucket or its objects, overriding inherited project settings.

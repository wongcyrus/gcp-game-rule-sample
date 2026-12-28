# Google Cloud Secret Manager Basics

Google Cloud Secret Manager is a secure and convenient storage system for API keys, passwords, certificates, and other sensitive configuration data. It provides a central place and single source of truth to manage, access, and audit secrets across Google Cloud services.

## Secrets and Secret Versions

Secret Manager separates metadata from sensitive payload data using two core concepts:

- **Secret**: A project-level named container (`projects/<PROJECT>/secrets/<SECRET_ID>`) that holds metadata such as the replication policy, labels, rotation schedule, and IAM permissions. Creating a secret alone does not store any sensitive value.
- **Secret Version**: An immutable payload (`projects/<PROJECT>/secrets/<SECRET_ID>/versions/<VERSION_ID>`) stored inside a secret. Each time you add a new value, Secret Manager assigns an incrementing integer version number (`1`, `2`, `3`, ...).

### Version Lifecycle States

Every secret version is in one of three states:

- **Enabled**: The payload can be accessed by authorized workloads and users.
- **Disabled**: Access requests to this version are rejected, allowing safe staging or deprecation without deleting the data.
- **Destroyed**: The payload is permanently erased and cannot be recovered, while the version number remains reserved for auditability.

## Replication Policies

When creating a secret, you choose how Secret Manager replicates its encrypted payload across Google Cloud regions:

- **Automatic**: Google Cloud automatically manages replication across Google-managed locations using Google-managed encryption keys, providing high availability without manual region selection.
- **User-managed**: You explicitly select one or more Google Cloud regions where the secret payload is stored, which is useful for strict data residency or compliance requirements.

## Security and Access Control

Secret Manager encrypts all secret payloads at rest and in transit by default. Access is governed by Identity and Access Management (IAM) roles—for example, granting `roles/secretmanager.secretAccessor` allows a service account to read secret version payloads without granting permission to modify or delete the secret itself.

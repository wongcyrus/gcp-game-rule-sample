# Cloud Run Secret Manager Integration

## Overview
Applications running on Google Cloud Run frequently require API keys, database passwords, or signing tokens. Storing sensitive values directly in container images or plaintext environment variables risks exposing credentials in source control, deployment manifests, and console views. Integrating **Secret Manager** with **Cloud Run** allows services to retrieve secret payloads securely at runtime without baking credentials into code.

## Environment Variables vs. Volume Mounts
Cloud Run supports two mechanisms for consuming Secret Manager secrets:

- **Environment Variables (`secret_key_ref`)**:
  - Injects a secret version's payload into a container environment variable (for example, `APP_API_KEY`) when the container instance starts.
  - Ideal for standard twelve-factor applications that read configuration from process environment variables.
  - Note that referencing `latest` resolves the active version at container startup; existing warm instances keep their startup value until a new instance starts or a new revision deploys.

- **Volume Mounts**:
  - Mounts a secret as a read-only file inside the container filesystem (for example, `/etc/secrets/api-key`).
  - Ideal for multi-line certificates, JSON credentials, or applications designed to reload secrets from disk when `latest` is updated.

## Least-Privilege IAM and Runtime Service Accounts
By default, Cloud Run services run under a service identity. Best practice is to assign a dedicated, task-scoped **runtime service account** to each Cloud Run service rather than sharing the default Compute Engine service account.

To read a secret from Secret Manager, the Cloud Run service's **runtime service account** requires:
- **`roles/secretmanager.secretAccessor`** (*Secret Manager Secret Accessor*): Grants `secretmanager.versions.access` to read secret payloads.

Avoid granting broader roles:
- **`roles/secretmanager.viewer`** only allows viewing secret metadata (`secrets.get`) and **cannot** read secret payloads, causing Cloud Run secret injection to fail.
- **`roles/secretmanager.admin`** grants permission to create, modify, and destroy secrets and IAM policies—violating the principle of least privilege for an application runtime identity.

Scope the `roles/secretmanager.secretAccessor` binding to the **specific secret resource** rather than the entire project whenever possible, ensuring a compromised service cannot read unrelated secrets in the same project.

## Troubleshooting Startup Permission Failures
When Cloud Run deploys a revision that references a Secret Manager secret, the platform validates and resolves the secret payload before routing traffic:

1. **Permission Denied on Secret**:
   - **Symptom**: Revision deployment fails with a permission error stating the runtime service account lacks `secretmanager.versions.access` on the target secret.
   - **Fix**: Verify the Cloud Run service's **Security** > **Service account** setting, then inspect the target secret's **Permissions** tab in Secret Manager and grant `roles/secretmanager.secretAccessor` to that exact service account email.

2. **Disabled or Destroyed Secret Version**:
   - **Symptom**: Revision fails to start because the pinned version (or `latest`) has no enabled version.
   - **Fix**: Confirm the secret has at least one **Enabled** version in Secret Manager.

3. **IAM Propagation Delay**:
   - **Symptom**: Deploying a revision immediately after granting `roles/secretmanager.secretAccessor` occasionally fails once.
   - **Fix**: Wait 15–30 seconds for IAM policy propagation and redeploy the revision.

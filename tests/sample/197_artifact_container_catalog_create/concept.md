# Google Cloud Artifact Registry Concepts

## What Is Artifact Registry?

Google Cloud Artifact Registry is a fully managed service for storing, managing, and securing container images and language packages (such as Docker, Maven, npm, Python, and Go) in one place. It is the evolution of Container Registry and provides regionalized storage, fine-grained IAM access control, vulnerability scanning, and lifecycle cleanup policies.

## Key Concepts

### 1. Repository Format

Each Artifact Registry repository is created with a specific package format—such as **Docker** for OCI/Docker container images, **Python** for PyPI packages, **Maven** for Java artifacts, or **npm** for Node.js packages. The format cannot be changed after the repository is created, and it determines the registry hostname and client tooling used to push and pull artifacts (for example, `REGION-docker.pkg.dev/PROJECT_ID/REPOSITORY_ID`).

### 2. Repository Modes

Artifact Registry supports several repository modes depending on how artifacts are stored and fetched:

- **Standard**: Stores private packages and container images pushed directly by your build pipelines or developers. This is the default mode for internal artifact catalogs.
- **Remote**: Acts as a pull-through cache for public upstream registries (such as Docker Hub, PyPI, or Maven Central), reducing external network latency and improving supply-chain reliability.
- **Virtual**: Aggregates multiple upstream Standard or Remote repositories behind a single endpoint so clients can resolve packages from one unified URL.

### 3. Regional vs. Multi-Regional Placement

When creating a repository, you choose between a **Region** (single geographic region) or a **Multi-Region** (broad geographic area such as `us`, `europe`, or `asia`):

- **Regional repositories** keep container images close to compute services (such as Cloud Run or Google Kubernetes Engine) in the same region, minimizing pull latency and avoiding cross-region network egress charges.
- **Multi-regional repositories** replicate images across a wider geographic area for broader availability across multiple regions.

### 4. Access Control and Security

Artifact Registry integrates with Cloud IAM at both the project and repository level. Rather than granting broad project-wide storage permissions, teams can assign least-privilege roles such as `roles/artifactregistry.reader` for runtime workloads pulling images and `roles/artifactregistry.writer` for CI/CD pipelines pushing new builds. Repositories also encrypt stored artifacts at rest by default using Google-owned and Google-managed encryption keys.

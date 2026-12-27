# Google Cloud Artifact Registry Remote Repositories

## Overview
Containerized workloads frequently depend on public base images and third-party packages hosted in external registries such as Docker Hub, Maven Central, PyPI, or npm. Pulling those artifacts directly from external registries on every CI/CD build or node scale-out increases network egress latency and exposes pipelines to upstream rate limits or transient outages.

An **Artifact Registry remote repository** acts as a regional **pull-through caching proxy** inside Google Cloud. Instead of pulling directly from an external registry, clients and workloads pull through the Artifact Registry repository endpoint.

## How Pull-Through Caching Works
1. **Cache Miss (First Pull)**: When a client requests an image tag or digest from the remote repository that has not been cached yet, Artifact Registry fetches the manifest and layers from the configured upstream registry, stores a cached copy in the regional repository, and returns the image to the client.
2. **Cache Hit (Subsequent Pulls)**: Future requests for the same immutable digest or cached artifact are served directly from Artifact Registry's regional storage within Google Cloud—delivering lower latency, higher availability, and no repeated external network transfer.
3. **Read-Only Proxy Semantics**: Remote repositories only cache artifacts retrieved from upstream; you cannot push custom local builds directly into a remote repository (use a **Standard** repository for locally built images, or a **Virtual** repository to unify both behind a single endpoint).

## Public vs. Custom Upstream Sources
When creating a remote repository in Artifact Registry, you choose the artifact **format** (such as Docker) and configure the **upstream source**:
- **Public Upstreams**: Built-in presets for well-known public registries—for example, **Docker Hub** (`DOCKER_HUB`) for Docker repositories—require no manual registry URL configuration. Optional upstream credentials stored in Secret Manager can still be attached if your organization uses a paid or authenticated account for higher pull quotas.
- **Custom Upstreams**: You can point a remote repository at a self-hosted or third-party private registry URL (for example, a corporate registry or another cloud registry), optionally paired with a Secret Manager secret for authentication.

## Security and Operational Benefits
- **Resilience Against Rate Limits and Outages**: Caching frequently used base images locally shields CI/CD runners and Kubernetes clusters from Docker Hub pull rate limits and external registry downtime.
- **Centralized Governance**: Access to cached images is controlled through Google Cloud IAM permissions and VPC Service Controls rather than distributing external registry credentials to every workload.
- **Artifact Analysis and Cleanup**: Cached images stored in Artifact Registry can be scanned for vulnerabilities via Artifact Analysis and managed with repository cleanup policies to evict stale cached layers.

# Campus Event Hub — DevOps Capstone Report

**Student:** Aman  
**Roll number:** 2301010180  
**Course:** DevOps Automation  
**Project:** End-to-end software delivery platform  
**Application topic:** Campus event registration

## Abstract

This project builds a small web application for publishing campus events and registering attendees, then automates its delivery from source control to a Kubernetes cluster. GitHub Actions runs automated checks, dependency and source-code scans, creates a versioned container image, scans the image, and updates the deployment manifest. Argo CD reconciles Kubernetes with the Git repository. Terraform provisions a local Kind cluster, Ansible configures its namespace policies, Prometheus and Grafana provide metrics dashboards, and container logs are emitted to stdout for collection by Loki/Alloy. A blue-green procedure demonstrates safe traffic switching and rollback.

## Problem statement and objectives

Student event registrations are often managed using disconnected forms and spreadsheets. The Event Hub provides a simple listing and seat-reservation page. The DevOps objective is to make its delivery repeatable and observable while applying basic security controls. Objectives: automate testing and image delivery; run the app in containers and Kubernetes; codify cluster setup; expose health and metrics endpoints; scan source, dependencies and image; support controlled rollout and rollback.

## Application design

The Flask application lists events from PostgreSQL and accepts attendee registrations. It validates required fields, email shape and event IDs, enforces one registration per email and event, checks capacity, and writes through parameterized SQL. PostgreSQL is used in both Compose and Kubernetes. The app exposes `/health/live`, `/health/ready`, `/api/version`, `/api/events`, `/api/register` and `/metrics`. It has no login and is a teaching demo; it must not be exposed to real student data without authentication, privacy controls and operational review.

## Architecture and lifecycle

1. A student pushes a code change to GitHub.
2. GitHub Actions installs pinned Python dependencies, runs pytest, Bandit, pip-audit and Trivy filesystem scanning.
3. On the main branch, the pipeline builds a non-root multi-stage image and pushes a commit-SHA tag to GHCR. Trivy scans the built image.
4. The workflow updates the Kustomize image tag and commits the desired state.
5. Argo CD notices the Git change and synchronizes the Kubernetes Deployment. Readiness probes prevent unready pods from receiving traffic.
6. Prometheus scrapes `/metrics`; Grafana displays request rate and p95 latency. Application logs go to stdout and can be collected by Loki/Alloy.

## Tool selection

| Concern | Tool | Purpose |
| --- | --- | --- |
| Version control | Git and GitHub | Change history and review |
| CI/CD | GitHub Actions | Tests, scans, image, GitOps commit |
| Container | Docker | Reproducible runtime image |
| Registry | GitHub Container Registry | Immutable commit-SHA image tags |
| Orchestration | Kubernetes / Kind | App and PostgreSQL workloads |
| Infrastructure | Terraform | Reproducible local cluster |
| Configuration | Ansible | Namespace and quota setup |
| GitOps | Argo CD | Desired-state reconciliation |
| Metrics | Prometheus and Grafana | Scraping and dashboards |
| Logs | stdout with Loki/Alloy collection option | Centralized log path |
| Security | Bandit, pip-audit, Trivy, pod security context | Static, dependency, image and runtime hardening |

## Security and reliability controls

The image runs as a non-root user. Kubernetes drops Linux capabilities, disallows privilege escalation, uses a read-only root filesystem, sets CPU/memory requests and limits, and configures startup, liveness and readiness probes. Secrets are represented by Kubernetes Secret references and an ignored local file; production secrets should come from a secret manager. The CI workflow requests only necessary GitHub token permissions. Images are tagged by commit SHA. PostgreSQL data uses a persistent volume in Kubernetes and a named volume in Compose.

## Deployment strategy and recovery

The normal GitOps path updates the stable deployment. The optional blue-green manifest starts a second Deployment labeled `track=green`. After green pods pass readiness checks, `scripts/blue-green-switch.sh green` patches the Service selector. If errors appear, switch back with `scripts/blue-green-switch.sh stable`. Keep the old deployment until the new version has been observed. Database schema changes require backward-compatible migration planning; the demo does not provide automated database backups.

## Observability

The app tracks request totals by method, endpoint and status and request duration by endpoint. Prometheus scrapes these at 15-second intervals; the provisioned Grafana dashboard plots request rate and p95 duration. Readiness and liveness are separate. Logs are written to stdout with request path, method and status and can be collected with the cluster's container log agent.

## Reproduction

Local app: copy `.env.example` to `.env`, update values, and run `docker compose up --build -d --wait`. Open `http://localhost:8090`. Run `docker compose -f compose.test.yml run --rm test` to execute tests. The cluster, GitOps, observability and blue-green steps are documented in `README.md` and `docs/RUNBOOK.md`.

## Limitations and future work

SQLite is not used; the application depends on PostgreSQL. The Kubernetes database is a single replica and needs a tested backup/restore strategy for real availability. The app has no authentication, payment flow, email delivery or personal-data retention controls. Loki/Alloy deployment is described but not bundled as an always-on production logging stack. The local Kind cluster is a learning environment, not a production cloud cluster. Follow-up work includes managed PostgreSQL, external secret management, network policies, backup jobs, a real load test, alert rules, image signing and staging approvals.

## Conclusion

Campus Event Hub demonstrates a complete learning-oriented delivery path: version control, automated verification, security scans, image publishing, Kubernetes deployment, GitOps reconciliation, infrastructure automation, monitoring, log collection, controlled rollout and manual rollback. Its documentation distinguishes runnable local components from integrations requiring cluster credentials and configuration.

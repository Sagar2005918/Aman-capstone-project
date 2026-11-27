# Viva Guide

## 30-second summary

Campus Event Hub is a Flask and PostgreSQL app for listing campus events and registering attendees. GitHub Actions tests and scans code, builds and scans an immutable container, then updates Kubernetes desired state in Git. Argo CD synchronizes the cluster. Terraform creates a local Kind cluster, Ansible configures its namespace, and Prometheus/Grafana observe request metrics. A blue-green Service switch supports release and rollback.

## Common questions

**Why use Docker?** It packages the app and dependencies in a consistent runtime.

**Why Kubernetes?** It keeps the requested state, replaces failed pods, checks health and exposes a Service.

**What is GitOps here?** Git stores the desired Kubernetes manifests; Argo CD continuously compares the cluster with Git and synchronizes changes.

**What is the difference between liveness and readiness?** Liveness tells Kubernetes whether to restart a stuck process. Readiness tells it whether the pod should receive traffic; this app checks database access for readiness.

**How is the pipeline secured?** It scans source, dependencies and container image, uses limited token permissions, avoids committing secrets, and runs the app without root privileges.

**How does blue-green work?** Stable and green app versions run separately. After green is healthy, a Service selector changes which set receives traffic. The selector can be switched back for a manual rollback.

**How is data preserved?** PostgreSQL stores data on a persistent volume. A production deployment also needs backup/restore testing and database high availability.

**What do Prometheus and Grafana do?** Prometheus scrapes numeric metrics; Grafana queries and displays them in dashboards.

**What are the limitations?** The demo has no authentication, uses a single database pod, and the Kind environment is local. Logging backend and secret management need additional production configuration.

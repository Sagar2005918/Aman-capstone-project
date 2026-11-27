# Campus Event Hub — DevOps Automation Capstone

**Student:** Aman · **Roll No.:** 2301010180  
**Application:** Campus event registration portal  

A beginner-friendly full lifecycle DevOps lab: Flask + PostgreSQL app, GitHub Actions CI/CD, Docker, Kubernetes, Terraform, Ansible, Argo CD GitOps, Prometheus/Grafana, security scanning, stdout log collection and a manual blue-green rollout with rollback.

## What the application does

Lists campus events and lets a visitor reserve a seat. The API checks required fields, prevents duplicate registrations and rejects registrations after the event is full. Routes include `GET /api/events`, `POST /api/register`, `/health/live`, `/health/ready`, `/api/version` and `/metrics`.

## Architecture

```mermaid
flowchart LR
  Git["GitHub commit"] --> CI["Actions tests and scans"]
  CI --> Image["GHCR image by commit SHA"]
  Image --> GitOps["Kustomize tag update in Git"]
  GitOps --> Argo["Argo CD sync"]
  Argo --> K8s["Kubernetes app and PostgreSQL"]
  K8s --> Obs["Prometheus, Grafana, log collector"]
```

## Stack

| Area | Component |
| --- | --- |
| Application | Flask, Gunicorn, PostgreSQL |
| Tests | pytest |
| CI and security | GitHub Actions, Bandit, pip-audit, Trivy |
| Container | Multi-stage Dockerfile, non-root runtime |
| Registry | GitHub Container Registry |
| Orchestration and delivery | Kubernetes, Kustomize, Argo CD |
| Infrastructure | Terraform + Kind; Ansible namespace quota |
| Monitoring | Prometheus + provisioned Grafana dashboard |
| Logging | stdout; optional Loki + Grafana Alloy collection |
| Strategy | Blue-green Service selector switch; manual rollback |

## Quick start

```bash
cp .env.example .env
# Edit .env and change demo passwords
docker compose --env-file .env up --build -d --wait
```

Open **http://localhost:8090**. Run tests with `docker compose -f compose.test.yml run --rm test`.

## Publish and deploy

1. This project is already in `Sagar2005918/Aman-capstone-project`.
2. The Kubernetes and Argo CD manifests are configured for this repository; update the GHCR package settings before deploying.
3. Ensure Actions can write packages and contents; protect `main` and require the CI checks.
4. Install Kind, Terraform, kubectl, Ansible and Argo CD; follow [the runbook](docs/RUNBOOK.md).
5. Configure a Kubernetes Secret from `kubernetes/base/secret.example.yaml` and never commit real secret values.
6. After a passing main build, Actions pushes the SHA image and commits its new tag. Argo CD reconciles the manifests.

## Project documents

- [Detailed capstone report (PDF, approximately 40 pages)](docs/Campus_Event_Hub_DevOps_Capstone_Report.pdf)
- [Capstone report summary](docs/REPORT.md)
- [Setup, operations and rollback runbook](docs/RUNBOOK.md)
- [Viva preparation](docs/VIVA_GUIDE.md)

## Important scope notes

This is a reproducible student lab. It is not a live production service: authentication, real student-data privacy controls, managed database high availability, automated database backups, production secret management, and a fully bundled Loki stack still require implementation. The database is single-replica. Do not use real attendee information in the demo.

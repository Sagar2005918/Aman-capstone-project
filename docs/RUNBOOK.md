# Runbook

## 1. Run the app locally

Requirements: Docker Engine with Compose.

```bash
cp .env.example .env
# Replace local passwords and secret key in .env
docker compose --env-file .env up --build -d --wait
docker compose ps
```

Open `http://localhost:8090`. API: `GET /api/events`; readiness: `GET /health/ready`; metrics: `GET /metrics`. Register through the form or `curl -X POST http://localhost:8090/api/register -H 'Content-Type: application/json' -d '{"name":"Aman","email":"aman@example.com","event_id":1}'`.

## 2. Run tests

`docker compose -f compose.test.yml run --rm test`

## 3. Prepare GitHub delivery

This repository is `Sagar2005918/Aman-capstone-project`; Kubernetes and Argo CD manifests use this repository and the image `ghcr.io/sagar2005918/aman-capstone-project`. Enable GitHub Actions and configure the GHCR package to allow the Kubernetes cluster to pull the image. The workflow uses `GITHUB_TOKEN`; grant the repo Actions permission to write packages and contents. Protect `main` and require the verify job for pull requests.

## 4. Create a local cluster

Install Docker, Terraform, kubectl, Kind, Ansible and the Ansible `kubernetes.core` collection.

```bash
cd infrastructure/terraform
terraform init && terraform plan && terraform apply
cd ../ansible
ansible-galaxy collection install kubernetes.core
ansible-playbook configure-cluster.yml
```

Create `kubernetes/base/secret.yaml` from `kubernetes/base/secret.example.yaml`, replace credentials, then apply it. Do not commit `secret.yaml`.

```bash
kubectl apply -f ../../kubernetes/base/secret.yaml
kubectl apply -f ../../kubernetes/base
```

For GitOps, install Argo CD into the cluster, update `infrastructure/argocd-application.yaml` with the repository URL, and apply it. Argo CD requires access to this Git repository. The CI workflow will then update the image tag after a successful main-branch build.

## 5. Monitoring

For the local Compose app, run `docker compose up -d` then `cd monitoring && docker compose up -d`. Open Prometheus on `localhost:9090` and Grafana on `localhost:3000`. Change the sample Grafana password. The app target uses `host.docker.internal:8090`, available on Docker Desktop; on Linux, configure a host-gateway mapping or use the cluster ServiceMonitor approach.

For Kubernetes, configure Prometheus to scrape the `campus-event-hub` Service on `/metrics`; the pod annotations are included in the manifest. Logs are available with `kubectl logs -n campus-event-hub deploy/eventhub`; install Grafana Alloy and Loki for centralized collection.

## 6. Blue-green release and rollback

Apply `kubernetes/blue-green/green.yaml` with the desired new image, wait for the green pods to be ready, then run `scripts/blue-green-switch.sh green`. Check `/health/ready`, the app version and Grafana. Roll back using `scripts/blue-green-switch.sh stable`. Keep stable pods available until the release is verified. Both versions use the same database, so use backward-compatible schema changes.

## 7. Troubleshooting

- App not ready: `kubectl describe pod` and `kubectl logs`; check the DB Service, credentials and PVC.
- Compose DB startup: run `docker compose logs db`; confirm `.env` DB values match.
- No metrics: check `curl localhost:8090/metrics` and Prometheus target status.
- Image pull denied: set GHCR package visibility or configure an image pull secret.
- Rollback refused: confirm a ready pod exists with `kubectl get pods -n campus-event-hub -l track=stable`.
- Reset local data: `docker compose down -v` deletes the named PostgreSQL volume. This is destructive to local demo data.

## 8. Clean up

`cd infrastructure/terraform && terraform destroy` removes the local Kind cluster.

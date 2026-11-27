# Centralized logs (Loki + Alloy)

For the beginner lab, the application emits structured key/value request logs to stdout. In Kubernetes, the container runtime stores stdout; install Grafana Alloy as a DaemonSet (or use your cluster's managed collector) to ship container logs to Loki. This repo keeps the logging backend optional so the app and CI lab stay lightweight.

Example local inspection: `docker compose logs -f app`.

For a local Loki demo, run Grafana Loki and Alloy with the official images, mount the Docker log directory read-only, and configure Alloy's `loki.source.docker` to forward to `http://loki:3100/loki/api/v1/push`. Do not expose Loki publicly without authentication/network controls.

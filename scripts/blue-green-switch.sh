#!/usr/bin/env bash
set -euo pipefail
NAMESPACE=campus-event-hub
TRACK=${1:-}
if [[ "$TRACK" != stable && "$TRACK" != green ]]; then echo "Usage: $0 stable|green" >&2; exit 2; fi
READY="$(kubectl get pods -n "$NAMESPACE" -l "app=eventhub,track=$TRACK" -o jsonpath='{.items[?(@.status.containerStatuses[0].ready==true)].metadata.name}' 2>/dev/null || true)"
if [[ -z "$READY" ]]; then echo "No ready $TRACK pods; traffic was not switched." >&2; exit 1; fi
kubectl patch service eventhub -n "$NAMESPACE" --type merge -p "{"spec":{"selector":{"app":"eventhub","track":"$TRACK"}}}"
echo "Service now routes to $TRACK. Roll back with: $0 stable"

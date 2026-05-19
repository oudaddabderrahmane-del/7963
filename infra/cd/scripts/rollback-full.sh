#!/bin/bash
set -euo pipefail

NAMESPACE="${1:-7963-prod}"
SERVICE="${2:-all}"
TIMEOUT="${3:-300}"

echo "=== 7963 Rollback System ==="

if [ "$SERVICE" = "all" ]; then
    for svc in api-gateway feed-service chat-service ai-service media-service search-service notification-service live-service moderation-service monetization-service; do
        echo "Rolling back $svc..."
        kubectl rollout undo deployment/$svc -n $NAMESPACE --timeout="${TIMEOUT}s" || true
    done
else
    echo "Rolling back $SERVICE..."
    kubectl rollout undo deployment/$SERVICE -n $NAMESPACE --timeout="${TIMEOUT}s"
fi

echo "=== Running health checks ==="
for pod in $(kubectl get pods -n $NAMESPACE -o name | head -5); do
    kubectl wait --for=condition=Ready $pod -n $NAMESPACE --timeout=60s || echo "Warning: $pod not ready"
done

echo "=== Rollback complete ==="

#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

usage() {
  cat <<EOF
Usage: $(basename "$0") <service-name> <replicas> [options]

Scale a service to the specified number of replicas.

Arguments:
  service-name   Name of the service (e.g., auth-service, feed-service)
  replicas       Desired number of replicas (integer, 0-100)

Options:
  -e, --environment ENV  Target environment (staging | production, default: production)
  -t, --timeout SECS     Timeout for rollout (default: 180)
  -p, --permanent        Update HPA min/max replicas to match
  -n, --dry-run          Print what would be done without making changes
  -h, --help             Show this help message

Examples:
  $(basename "$0") auth-service 5
  $(basename "$0") feed-service 10 -e staging
  $(basename "$0") ai-service 3 -p
  $(basename "$0") media-service 0 -n
EOF
  exit 0
}

ENVIRONMENT="production"
TIMEOUT=180
PERMANENT=false
DRY_RUN=false

while [[ $# -gt 0 ]]; do
  case $1 in
    -e|--environment) ENVIRONMENT="$2"; shift 2 ;;
    -t|--timeout) TIMEOUT="$2"; shift 2 ;;
    -p|--permanent) PERMANENT=true; shift ;;
    -n|--dry-run) DRY_RUN=true; shift ;;
    -h|--help) usage ;;
    -*)
      echo "Unknown option: $1" >&2
      usage
      ;;
    *)
      if [ -z "${SERVICE_NAME:-}" ]; then
        SERVICE_NAME="$1"
      elif [ -z "${REPLICAS:-}" ]; then
        REPLICAS="$1"
      fi
      shift
      ;;
  esac
done

if [ -z "${SERVICE_NAME:-}" ] || [ -z "${REPLICAS:-}" ]; then
  echo "ERROR: Missing required arguments" >&2
  usage
fi

if ! [[ "$REPLICAS" =~ ^[0-9]+$ ]] || [ "$REPLICAS" -gt 100 ]; then
  echo "ERROR: Replicas must be an integer between 0 and 100" >&2
  exit 1
fi

case "$ENVIRONMENT" in
  staging)
    K8S_NAMESPACE="7963-staging"
    ;;
  production)
    K8S_NAMESPACE="7963-platform"
    ;;
  *)
    echo "ERROR: Invalid environment '$ENVIRONMENT'" >&2
    exit 1
    ;;
esac

K8S_DEPLOYMENT="$SERVICE_NAME"
HPA_NAME="$SERVICE_NAME"

check_prerequisites() {
  if ! command -v kubectl &>/dev/null; then
    echo "ERROR: kubectl is required but not installed" >&2
    exit 1
  fi

  if ! kubectl get namespace "$K8S_NAMESPACE" &>/dev/null; then
    echo "ERROR: Namespace '$K8S_NAMESPACE' does not exist" >&2
    exit 1
  fi

  if ! kubectl get deployment "$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE" &>/dev/null; then
    echo "ERROR: Deployment '$K8S_DEPLOYMENT' not found" >&2
    exit 1
  fi

  if [ ! command -v jq &>/dev/null ]; then
    echo "WARNING: jq not found, limited functionality"
  fi
}

scale_deployment() {
  echo "Scaling $SERVICE_NAME to $REPLICAS replicas in $ENVIRONMENT..."

  if [ "$DRY_RUN" = true ]; then
    echo "[DRY-RUN] kubectl scale deployment/$K8S_DEPLOYMENT -n $K8S_NAMESPACE --replicas=$REPLICAS"
    if [ "$PERMANENT" = true ]; then
      echo "[DRY-RUN] Would update HPA $HPA_NAME min/max replicas"
    fi
    exit 0
  fi

  local current_replicas
  current_replicas=$(kubectl get deployment "$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    -o jsonpath='{.spec.replicas}')
  echo "Current replicas: $current_replicas"

  if [ "$current_replicas" -eq "$REPLICAS" ]; then
    echo "Already at $REPLICAS replicas, no change needed"
    exit 0
  fi

  kubectl scale "deployment/$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    --replicas="$REPLICAS"

  echo "Waiting for rollout..."
  if ! kubectl rollout status "deployment/$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    --timeout="${TIMEOUT}s"; then
    echo "WARNING: Rollout did not complete within $TIMEOUT seconds"
  fi

  local new_replicas
  new_replicas=$(kubectl get deployment "$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    -o jsonpath='{.status.readyReplicas}')
  echo "Ready replicas: ${new_replicas:-0}"
}

update_hpa() {
  if ! kubectl get hpa "$HPA_NAME" -n "$K8S_NAMESPACE" &>/dev/null; then
    echo "HPA not found for $SERVICE_NAME, skipping"
    return
  fi

  echo "Updating HPA $HPA_NAME..."

  local new_min="$REPLICAS"
  local new_max=$((REPLICAS * 2))
  if [ "$new_max" -gt 100 ]; then
    new_max=100
  fi
  if [ "$new_max" -lt "$new_min" ]; then
    new_max=$((new_min + 1))
  fi

  kubectl patch hpa "$HPA_NAME" -n "$K8S_NAMESPACE" \
    --type=merge \
    -p "{\"spec\":{\"minReplicas\":$new_min,\"maxReplicas\":$new_max}}"

  echo "HPA updated: min=$new_min, max=$new_max"
}

verify_scaling() {
  echo ""
  echo "=== Verification ==="

  local pods
  pods=$(kubectl get pods -n "$K8S_NAMESPACE" \
    -l "app=$SERVICE_NAME" \
    --no-headers 2>/dev/null | wc -l)
  echo "Current pods: $pods"

  local ready
  ready=$(kubectl get pods -n "$K8S_NAMESPACE" \
    -l "app=$SERVICE_NAME" \
    -o jsonpath='{.items[?(@.status.phase=="Running")].status.phase}' 2>/dev/null | wc -w)
  echo "Running pods: $ready"
}

main() {
  check_prerequisites

  echo "=== Scaling $SERVICE_NAME ==="
  echo "  Environment: $ENVIRONMENT"
  echo "  Namespace:   $K8S_NAMESPACE"
  echo "  Replicas:    $REPLICAS"
  echo "  Permanent:   $PERMANENT"
  echo ""

  if [ "$REPLICAS" -eq 0 ]; then
    echo "WARNING: Scaling to 0 replicas will make the service unavailable!"
    read -rp "Are you sure? [y/N]: " CONFIRM
    if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
      echo "Cancelled"
      exit 0
    fi
  fi

  scale_deployment
  verify_scaling

  if [ "$PERMANENT" = true ]; then
    update_hpa
  fi

  echo ""
  echo "=== Scaling Complete ==="
  echo "$SERVICE_NAME is now scaled to $REPLICAS replicas"
}

main

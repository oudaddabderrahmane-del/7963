#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

usage() {
  cat <<EOF
Usage: $(basename "$0") <service-name> [revision]

Rolls back a service to a previous revision.

Arguments:
  service-name   Name of the service (e.g., auth-service, feed-service)
  revision       Revision number to rollback to (default: previous revision)

Options:
  -n, --dry-run  Print what would be done without making changes
  -l, --list     List available revisions
  -e, --environment ENV  Target environment (staging | production, default: production)
  -h, --help     Show this help message

Examples:
  $(basename "$0") auth-service
  $(basename "$0") feed-service 3
  $(basename "$0") ai-service --list
  $(basename "$0") monetization-service -e staging
EOF
  exit 0
}

DRY_RUN=false
LIST_REVISIONS=false
ENVIRONMENT="production"
POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
  case $1 in
    -n|--dry-run) DRY_RUN=true; shift ;;
    -l|--list) LIST_REVISIONS=true; shift ;;
    -e|--environment) ENVIRONMENT="$2"; shift 2 ;;
    -h|--help) usage ;;
    -*)
      echo "Unknown option: $1" >&2
      usage
      ;;
    *)
      POSITIONAL_ARGS+=("$1")
      shift
      ;;
  esac
done

set -- "${POSITIONAL_ARGS[@]}"

if [ $# -lt 1 ]; then
  echo "ERROR: Service name is required" >&2
  usage
fi

SERVICE_NAME="$1"
REVISION="${2:-}"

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
    echo "ERROR: Deployment '$K8S_DEPLOYMENT' not found in namespace '$K8S_NAMESPACE'" >&2
    exit 1
  fi
}

list_revisions() {
  echo "=== Rollout History for $SERVICE_NAME ($ENVIRONMENT) ==="
  kubectl rollout history "deployment/$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE"
}

perform_rollback() {
  local rollback_args=()
  rollback_args+=("deployment/$K8S_DEPLOYMENT")
  rollback_args+=("-n" "$K8S_NAMESPACE")

  if [ -n "$REVISION" ]; then
    rollback_args+=("--to-revision=$REVISION")
    echo "Rolling back $SERVICE_NAME to revision $REVISION..."
  else
    echo "Rolling back $SERVICE_NAME to previous revision..."
  fi

  if [ "$DRY_RUN" = true ]; then
    echo "[DRY-RUN] kubectl rollout undo ${rollback_args[*]}"
    exit 0
  fi

  local pre_rollout_image
  pre_rollout_image=$(kubectl get deployment "$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE" -o jsonpath='{.spec.template.spec.containers[0].image}')
  echo "Current image: $pre_rollout_image"

  kubectl rollout undo "${rollback_args[@]}"

  echo "Waiting for rollout to complete..."
  kubectl rollout status "deployment/$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    --timeout=300s

  local post_rollout_image
  post_rollout_image=$(kubectl get deployment "$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE" -o jsonpath='{.spec.template.spec.containers[0].image}')
  echo "New image: $post_rollout_image"
}

verify_rollback() {
  echo ""
  echo "=== Verifying Rollback ==="

  sleep 5

  local ready_replicas
  ready_replicas=$(kubectl get deployment "$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE" -o jsonpath='{.status.readyReplicas}')
  local desired_replicas
  desired_replicas=$(kubectl get deployment "$K8S_DEPLOYMENT" -n "$K8S_NAMESPACE" -o jsonpath='{.spec.replicas}')

  echo "Ready replicas: $ready_replicas / $desired_replicas"

  if [ "${ready_replicas:-0}" -lt "${desired_replicas:-1}" ]; then
    echo "WARNING: Not all replicas are ready after rollback"
    return 1
  fi

  local pod_name
  pod_name=$(kubectl get pods -n "$K8S_NAMESPACE" \
    -l "app=$SERVICE_NAME" \
    -o jsonpath='{.items[0].metadata.name}' 2>/dev/null || true)

  if [ -n "$pod_name" ]; then
    echo "Checking health endpoint on $pod_name..."
    kubectl exec -n "$K8S_NAMESPACE" "$pod_name" -- \
      wget -q -O- http://localhost:8000/health 2>/dev/null || \
    kubectl exec -n "$K8S_NAMESPACE" "$pod_name" -- \
      curl -sf http://localhost:8000/health 2>/dev/null || \
    echo "Health check endpoint not accessible, skipping"
  fi

  echo "Rollback verified successfully"
}

main() {
  check_prerequisites

  if [ "$LIST_REVISIONS" = true ]; then
    list_revisions
    exit 0
  fi

  echo "=== Rollback: $SERVICE_NAME ==="
  echo "  Environment: $ENVIRONMENT"
  echo "  Namespace:   $K8S_NAMESPACE"
  echo "  Revision:    ${REVISION:-previous}"
  echo ""

  list_revisions
  echo ""

  read -rp "Proceed with rollback? [y/N]: " CONFIRM
  if [[ ! "$CONFIRM" =~ ^[Yy]$ ]]; then
    echo "Rollback cancelled"
    exit 0
  fi

  perform_rollback
  verify_rollback

  echo ""
  echo "=== Rollback Complete ==="
}

main

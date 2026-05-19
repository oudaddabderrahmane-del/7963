#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

usage() {
  cat <<EOF
Usage: $(basename "$0") <service-name> <environment> <image-tag>

Deploys a single service to the specified environment.

Arguments:
  service-name   Name of the service (e.g., auth-service, feed-service)
  environment    Target environment (staging | production)
  image-tag      Docker image tag to deploy

Options:
  -n, --dry-run  Print what would be done without making changes
  -h, --help     Show this help message

Examples:
  $(basename "$0") auth-service staging staging-abc123
  $(basename "$0") feed-service production prod-def456
  $(basename "$0") ai-service production prod-ghi789 --dry-run
EOF
  exit 0
}

DRY_RUN=false
POSITIONAL_ARGS=()

while [[ $# -gt 0 ]]; do
  case $1 in
    -n|--dry-run) DRY_RUN=true; shift ;;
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

if [ $# -lt 3 ]; then
  echo "ERROR: Missing required arguments" >&2
  usage
fi

SERVICE_NAME="$1"
ENVIRONMENT="$2"
IMAGE_TAG="$3"

VALID_ENVIRONMENTS=("staging" "production")
if [[ ! " ${VALID_ENVIRONMENTS[*]} " =~ " ${ENVIRONMENT} " ]]; then
  echo "ERROR: Invalid environment '$ENVIRONMENT'. Must be one of: ${VALID_ENVIRONMENTS[*]}" >&2
  exit 1
fi

case "$ENVIRONMENT" in
  staging)
    K8S_NAMESPACE="7963-staging"
    REGISTRY="7963"
    ARGOCD_APP="7963-platform-staging"
    ;;
  production)
    K8S_NAMESPACE="7963-platform"
    REGISTRY="7963"
    ARGOCD_APP="7963-platform"
    ;;
esac

IMAGE="$REGISTRY/$SERVICE_NAME:$IMAGE_TAG"
K8S_DEPLOYMENT="$SERVICE_NAME"

echo "=== Deploying $SERVICE_NAME ==="
echo "  Environment: $ENVIRONMENT"
echo "  Namespace:   $K8S_NAMESPACE"
echo "  Image:       $IMAGE"
echo "  ArgoCD App:  $ARGOCD_APP"
echo "  Dry run:     $DRY_RUN"
echo ""

if [ "$DRY_RUN" = true ]; then
  echo "[DRY-RUN] Would deploy: $IMAGE to $K8S_NAMESPACE/$K8S_DEPLOYMENT"
  echo "[DRY-RUN] ArgoCD sync: $ARGOCD_APP"
  exit 0
fi

deploy_with_kubectl() {
  echo "Deploying via kubectl..."
  kubectl set image "deployment/$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    "$SERVICE_NAME=$IMAGE" \
    --record

  kubectl rollout status "deployment/$K8S_DEPLOYMENT" \
    -n "$K8S_NAMESPACE" \
    --timeout=300s

  echo "Rollout completed successfully"
}

deploy_with_argocd() {
  echo "Deploying via ArgoCD..."

  if ! command -v argocd &>/dev/null; then
    echo "ArgoCD CLI not found, falling back to kubectl"
    deploy_with_kubectl
    return
  fi

  argocd app set "$ARGOCD_APP" \
    --helm-set "$SERVICE_NAME.image.tag=$IMAGE_TAG" \
    --helm-set "global.imageTag=$IMAGE_TAG" || true

  argocd app sync "$ARGOCD_APP" \
    --revision HEAD \
    --prune \
    --timeout 300

  argocd app wait "$ARGOCD_APP" \
    --timeout 300 \
    --health

  echo "ArgoCD sync completed"
}

if command -v argocd &>/dev/null; then
  deploy_with_argocd
else
  deploy_with_kubectl
fi

echo ""
echo "=== Deployment Complete ==="
echo "Service: $SERVICE_NAME"
echo "Image: $IMAGE"
echo "Environment: $ENVIRONMENT"

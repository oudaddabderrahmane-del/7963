#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$PROJECT_ROOT"

CI="${CI:-false}"
COMMIT_SHA="${COMMIT_SHA:-$(git rev-parse --short HEAD 2>/dev/null || echo "latest")}"
IMAGE_TAG="${IMAGE_TAG:-$COMMIT_SHA}"
REGISTRY="${REGISTRY:-7963}"
AWS_REGION="${AWS_REGION:-us-east-1}"
PRUNE_OLDER_THAN="${PRUNE_OLDER_THAN:-7d}"

SERVICES=(
  "auth-service:8001"
  "user-service:8002"
  "rider-service:8003"
  "company-service:8004"
  "feed-service:8005"
  "ai-service:8006"
  "notification-service:8007"
  "live-service:8008"
  "monetization-service:8009"
  "search-service:8010"
  "media-service:8011"
)

BUILD_FRONTEND="${BUILD_FRONTEND:-true}"
PUSH_IMAGES="${PUSH_IMAGES:-true}"

echo "=== Building and Pushing Images ==="
echo "Registry: $REGISTRY"
echo "Tag: $IMAGE_TAG"
echo "Push: $PUSH_IMAGES"

# Authenticate with ECR
if [ "$PUSH_IMAGES" = "true" ] && [ -n "${AWS_ACCOUNT_ID:-}" ]; then
  echo "Authenticating with ECR..."
  aws ecr get-login-password --region "$AWS_REGION" | \
    docker login --username AWS --password-stdin "$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com" || {
    echo "WARNING: ECR authentication failed, continuing with build only"
    PUSH_IMAGES="false"
  }
fi

# Build and push service images
for SERVICE_MAPPING in "${SERVICES[@]}"; do
  SERVICE_NAME="${SERVICE_MAPPING%%:*}"
  PORT="${SERVICE_MAPPING##*:}"
  IMAGE_NAME="$REGISTRY/$SERVICE_NAME"

  echo ""
  echo "--- Building $SERVICE_NAME (port $PORT) ---"

  if [ -d "services/$SERVICE_NAME" ]; then
    docker build \
      -t "$IMAGE_NAME:$IMAGE_TAG" \
      -t "$IMAGE_NAME:latest" \
      --build-arg SERVICE_NAME="$SERVICE_NAME" \
      --build-arg PORT="$PORT" \
      --build-arg BUILDKIT_INLINE_CACHE=1 \
      --cache-from "$IMAGE_NAME:latest" \
      -f "services/$SERVICE_NAME/Dockerfile" \
      "services/$SERVICE_NAME" || {
      echo "ERROR: Failed to build $SERVICE_NAME"
      exit 1
    }

    if [ "$PUSH_IMAGES" = "true" ]; then
      echo "Pushing $IMAGE_NAME:$IMAGE_TAG..."
      docker push "$IMAGE_NAME:$IMAGE_TAG"
      docker push "$IMAGE_NAME:latest"
    fi
  else
    echo "WARNING: services/$SERVICE_NAME not found, skipping"
  fi
done

# Build and push frontend
if [ "$BUILD_FRONTEND" = "true" ] && [ -d "frontend" ]; then
  echo ""
  echo "--- Building frontend ---"
  IMAGE_NAME="$REGISTRY/frontend"

  docker build \
    -t "$IMAGE_NAME:$IMAGE_TAG" \
    -t "$IMAGE_NAME:latest" \
    --build-arg BUILDKIT_INLINE_CACHE=1 \
    --cache-from "$IMAGE_NAME:latest" \
    -f "frontend/Dockerfile" \
    "frontend" || {
    echo "ERROR: Failed to build frontend"
    exit 1
  }

  if [ "$PUSH_IMAGES" = "true" ]; then
    docker push "$IMAGE_NAME:$IMAGE_TAG"
    docker push "$IMAGE_NAME:latest"
  fi
fi

# Prune old images
if [ "$PUSH_IMAGES" = "true" ] && [ -n "${AWS_ACCOUNT_ID:-}" ]; then
  echo ""
  echo "=== Pruning old images (older than $PRUNE_OLDER_THAN) ==="
  for SERVICE_MAPPING in "${SERVICES[@]}"; do
    SERVICE_NAME="${SERVICE_MAPPING%%:*}"
    REPO_NAME="$REGISTRY/$SERVICE_NAME"

    aws ecr list-images \
      --repository-name "$REGISTRY/$SERVICE_NAME" \
      --filter "tagStatus=UNTAGGED" \
      --query 'imageIds[?timestamp<`'"$(date -d "$PRUNE_OLDER_THAN" +%Y-%m-%dT%H:%M:%S)"'`]' \
      --region "$AWS_REGION" | jq -r '.[] | @json' | \
      while read -r image; do
        aws ecr batch-delete-image \
          --repository-name "$REPO_NAME" \
          --image-ids "$image" \
          --region "$AWS_REGION" || true
      done
  done
fi

echo ""
echo "=== Build Complete ==="
echo "Images built with tag: $IMAGE_TAG"

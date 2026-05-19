#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$PROJECT_ROOT"

CI="${CI:-false}"
REPORT_DIR="${REPORT_DIR:-lint-results}"
EXIT_CODE=0

SERVICES=(
  "auth-service"
  "user-service"
  "rider-service"
  "company-service"
  "feed-service"
  "search-service"
  "media-service"
  "ai-service"
  "notification-service"
  "live-service"
  "monetization-service"
)

mkdir -p "$REPORT_DIR"

echo "=== Python Linting (Ruff) ==="
for service in "${SERVICES[@]}"; do
  if [ -d "services/$service" ]; then
    echo "[$service] ruff check..."
    ruff check "services/$service" --output-format=github 2>&1 | tee -a "$REPORT_DIR/ruff-results.txt" || ((EXIT_CODE++))
    echo "[$service] ruff format check..."
    ruff format --check "services/$service" 2>&1 | tee -a "$REPORT_DIR/ruff-format-results.txt" || ((EXIT_CODE++))
  fi
done

echo ""
echo "=== Python Type Checking (MyPy) ==="
for service in "${SERVICES[@]}"; do
  if [ -d "services/$service" ]; then
    echo "[$service] mypy..."
    mypy "services/$service" \
      --ignore-missing-imports \
      --warn-unused-configs \
      --no-strict-optional \
      --show-error-codes \
      2>&1 | tee -a "$REPORT_DIR/mypy-results.txt" || ((EXIT_CODE++))
  fi
done

echo ""
echo "=== Frontend Linting (ESLint) ==="
if [ -d "frontend" ]; then
  cd frontend
  if [ -f "package.json" ]; then
    npm install --silent
    npx eslint . --ext .ts,.tsx,.js,.jsx --format=compact 2>&1 | tee -a "$REPORT_DIR/eslint-results.txt" || ((EXIT_CODE++))
    npx prettier --check . 2>&1 | tee -a "$REPORT_DIR/prettier-results.txt" || ((EXIT_CODE++))
  fi
  cd "$PROJECT_ROOT"
fi

echo ""
echo "=== YAML Linting (Yamllint) ==="
if command -v yamllint &>/dev/null; then
  find . -name "*.yml" -o -name "*.yaml" | grep -v node_modules | grep -v .venv | \
    xargs yamllint --format github 2>&1 | tee -a "$REPORT_DIR/yamllint-results.txt" || ((EXIT_CODE++))
else
  echo "yamllint not found, skipping"
fi

echo ""
echo "=== Terraform Format Check ==="
if command -v terraform &>/dev/null && [ -d "infra/terraform" ]; then
  cd infra/terraform
  terraform fmt -recursive -check 2>&1 | tee -a "$REPORT_DIR/terraform-fmt-results.txt" || ((EXIT_CODE++))
  cd "$PROJECT_ROOT"
else
  echo "terraform not found or infra/terraform not present, skipping"
fi

echo ""
echo "=== Dockerfile Linting (Hadolint) ==="
if command -v hadolint &>/dev/null; then
  find . -name "Dockerfile*" -not -path "*/node_modules/*" \
    -exec hadolint {} \; 2>&1 | tee -a "$REPORT_DIR/hadolint-results.txt" || ((EXIT_CODE++))
else
  echo "hadolint not found, skipping"
fi

echo ""
echo "=== Summary ==="
echo "Lint issues found: $(grep -c 'error\|warning' "$REPORT_DIR"/*.txt 2>/dev/null || echo 0)"

if [ "$CI" = "true" ]; then
  echo "::set-output name=exit_code::$EXIT_CODE"
fi

exit $EXIT_CODE

#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
cd "$PROJECT_ROOT"

CI="${CI:-false}"
REPORT_DIR="${REPORT_DIR:-test-results}"
COVERAGE_THRESHOLD="${COVERAGE_THRESHOLD:-80}"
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

echo "=== Installing Dependencies ==="
pip install --upgrade pip
pip install -r requirements.txt -r requirements.dev.txt 2>&1 | tail -5

echo ""
echo "=== Running Ruff Linting ==="
for service in "${SERVICES[@]}"; do
  if [ -d "services/$service" ]; then
    echo "Linting $service..."
    ruff check "services/$service" --output-format=github || true
  fi
done

echo ""
echo "=== Running MyPy Type Checking ==="
mypy services --ignore-missing-imports --warn-unused-configs --no-strict-optional \
  --check-untyped-defs --disallow-any-unimported 2>&1 | tail -20 || true

echo ""
echo "=== Running Pytest with Coverage ==="
python -m pytest \
  --cov=services \
  --cov-report=xml:"$REPORT_DIR/coverage.xml" \
  --cov-report=term-missing \
  --cov-fail-under="$COVERAGE_THRESHOLD" \
  --junitxml="$REPORT_DIR/results.xml" \
  -v \
  --timeout=30 \
  --maxfail=5 \
  -x \
  tests/ 2>&1 | tee "$REPORT_DIR/pytest-output.txt"

PYTEST_EXIT=${PIPESTATUS[0]}

if [ "$PYTEST_EXIT" -ne 0 ]; then
  echo ""
  echo "WARNING: Pytest exited with code $PYTEST_EXIT (may fail coverage)"
fi

echo ""
echo "=== Coverage Summary ==="
coverage report --show-missing 2>/dev/null || true
coverage html -d "$REPORT_DIR/htmlcov" 2>/dev/null || true

echo ""
echo "=== Test Report ==="
python -c "
import xml.etree.ElementTree as ET
tree = ET.parse('$REPORT_DIR/results.xml')
root = tree.getroot()
testsuite = root[0]
total = int(testsuite.get('tests', 0))
failures = int(testsuite.get('failures', 0))
errors = int(testsuite.get('errors', 0))
skipped = int(testsuite.get('skipped', 0))
print(f'Total: {total} | Passed: {total - failures - errors - skipped} | Failed: {failures} | Errors: {errors} | Skipped: {skipped}')
" 2>/dev/null || echo "Test report generation skipped"

if [ "$CI" = "true" ]; then
  echo "::set-output name=test_exit::$PYTEST_EXIT"
fi

exit $PYTEST_EXIT

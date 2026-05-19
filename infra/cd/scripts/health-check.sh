#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

usage() {
  cat <<EOF
Usage: $(basename "$0") [options]

Checks health status of all 7963 microservices.

Options:
  -b, --base-url URL   Base URL for health checks (default: http://localhost)
  -t, --timeout SECS   Timeout per request in seconds (default: 10)
  -f, --format FORMAT  Output format: text|json|prometheus (default: text)
  -q, --quiet          Only output failures
  -h, --help           Show this help message

Examples:
  $(basename "$0")
  $(basename "$0") -b https://staging.7963.io -f json
  $(basename "$0") -b https://api.7963.io -t 5 -q
EOF
  exit 0
}

BASE_URL="http://localhost"
TIMEOUT=10
FORMAT="text"
QUIET=false

while [[ $# -gt 0 ]]; do
  case $1 in
    -b|--base-url) BASE_URL="${2%/}"; shift 2 ;;
    -t|--timeout) TIMEOUT="$2"; shift 2 ;;
    -f|--format) FORMAT="$2"; shift 2 ;;
    -q|--quiet) QUIET=true; shift ;;
    -h|--help) usage ;;
    *) echo "Unknown option: $1"; usage ;;
  esac
done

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

ALL_HEALTHY=true
declare -A RESULTS
declare -A RESPONSE_TIMES

check_service() {
  local service_name="$1"
  local port="$2"
  local url="$BASE_URL/health"
  local start_time end_time duration status_code response

  if [[ "$BASE_URL" == "http://localhost" ]]; then
    url="http://localhost:$port/health"
  fi

  start_time=$(date +%s%3N)

  if response=$(curl -sf -m "$TIMEOUT" -o /dev/null -w "%{http_code}:%{time_total}" "$url" 2>/dev/null); then
    status_code="${response%%:*}"
    duration="${response##*:}"
    end_time=$(date +%s%3N)
    duration=$((end_time - start_time))

    if [ "$status_code" -ge 200 ] && [ "$status_code" -lt 500 ]; then
      RESULTS["$service_name"]="healthy"
    else
      RESULTS["$service_name"]="degraded"
      ALL_HEALTHY=false
    fi
  else
    RESULTS["$service_name"]="unhealthy"
    ALL_HEALTHY=false
    duration=0
  fi

  RESPONSE_TIMES["$service_name"]="$duration"
}

for svc in "${SERVICES[@]}"; do
  service_name="${svc%%:*}"
  port="${svc##*:}"
  check_service "$service_name" "$port"
done

output_text() {
  local max_len=0
  for svc in "${!RESULTS[@]}"; do
    if [ ${#svc} -gt $max_len ]; then
      max_len=${#svc}
    fi
  done

  printf "%-${max_len}s | %-12s | %s\n" "Service" "Status" "Response Time"
  printf "%-${max_len}s-+-%s-+-%s\n" "$(printf '=%.0s' $(seq 1 $max_len))" "============" "=============="

  for svc in "${SERVICES[@]}"; do
    service_name="${svc%%:*}"
    status="${RESULTS[$service_name]}"
    resp_time="${RESPONSE_TIMES[$service_name]}"

    if [ "$QUIET" = true ] && [ "$status" = "healthy" ]; then
      continue
    fi

    case "$status" in
      healthy)   color="\033[32m"; icon="✓" ;;
      degraded)  color="\033[33m"; icon="⚠" ;;
      unhealthy) color="\033[31m"; icon="✗" ;;
    esac

    printf "${color}%-${max_len}s | %-12s | %dms\033[0m\n" \
      "$service_name" "$icon $status" "$resp_time"
  done

  echo ""
  if [ "$ALL_HEALTHY" = true ]; then
    echo -e "\033[32m✓ All services healthy\033[0m"
  else
    echo -e "\033[31m✗ Some services are unhealthy\033[0m"
  fi
}

output_json() {
  local first=true
  echo "{"
  echo "  \"timestamp\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\","
  echo "  \"base_url\": \"$BASE_URL\","
  echo "  \"all_healthy\": $ALL_HEALTHY,"
  echo "  \"services\": ["
  for svc in "${SERVICES[@]}"; do
    service_name="${svc%%:*}"
    port="${svc##*:}"
    status="${RESULTS[$service_name]}"
    resp_time="${RESPONSE_TIMES[$service_name]}"

    if [ "$first" = true ]; then
      first=false
    else
      echo ","
    fi

    echo -n "    {"
    echo -n "\"name\": \"$service_name\", "
    echo -n "\"port\": $port, "
    echo -n "\"status\": \"$status\", "
    echo -n "\"response_time_ms\": $resp_time"
    echo -n "}"
  done
  echo ""
  echo "  ]"
  echo "}"
}

output_prometheus() {
  echo "# HELP 7963_service_health Service health status (1=healthy, 0=unhealthy)"
  echo "# TYPE 7963_service_health gauge"
  for svc in "${SERVICES[@]}"; do
    service_name="${svc%%:*}"
    status="${RESULTS[$service_name]}"
    local val=0
    [ "$status" = "healthy" ] && val=1
    echo "7963_service_health{service=\"$service_name\"} $val"
  done

  echo ""
  echo "# HELP 7963_service_response_ms Service response time in milliseconds"
  echo "# TYPE 7963_service_response_ms gauge"
  for svc in "${SERVICES[@]}"; do
    service_name="${svc%%:*}"
    resp_time="${RESPONSE_TIMES[$service_name]}"
    echo "7963_service_response_ms{service=\"$service_name\"} $resp_time"
  done
}

case "$FORMAT" in
  json) output_json ;;
  prometheus) output_prometheus ;;
  text|*) output_text ;;
esac

if [ "$ALL_HEALTHY" = false ]; then
  exit 1
fi
exit 0

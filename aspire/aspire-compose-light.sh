#!/usr/bin/env bash

set -euo pipefail

APPHOST_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${APPHOST_DIR}/.." && pwd)"
COMPOSE_PROJECT_NAME="aspire-superset-light"
COMPOSE_FILE="${APPHOST_DIR}/docker-compose-aspire-local.yml"

# Aspire is often started with a short temporary HOME to avoid macOS socket
# path limits. Restore the user HOME so Docker Desktop can find its plugin.
REAL_HOME="$(dscl . -read "/Users/$(id -un)" NFSHomeDirectory | awk '{print $2}')"
export HOME="${REAL_HOME}"
export DOCKER_CONFIG="${DOCKER_CONFIG:-${HOME}/.docker}"
export DOCKER_BUILDKIT=1

cleanup() {
  docker compose \
    --project-name "${COMPOSE_PROJECT_NAME}" \
    --project-directory "${REPO_ROOT}" \
    -f "${COMPOSE_FILE}" \
    down --remove-orphans >/dev/null 2>&1 || true
}

trap cleanup EXIT INT TERM

docker compose \
  --project-name "${COMPOSE_PROJECT_NAME}" \
  --project-directory "${REPO_ROOT}" \
  -f "${COMPOSE_FILE}" \
  up --build --remove-orphans

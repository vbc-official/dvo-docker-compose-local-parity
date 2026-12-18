#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="127"
SKILL_SLUG="dvo-docker-compose-local-parity"
REPO_URL="https://github.com/vbc-official/dvo-docker-compose-local-parity.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Service Inventory" "List of application containers, databases, caches, queues, and reverse proxies."
  printf '  - %s: %s\n' "Startup & Readiness Probes" "Healthcheck commands, ports, intervals, and startup grace periods per service."
  printf '  - %s: %s\n' "Environment Configuration" "Non-secret defaults in .env.example and local secret injection strategy."
  printf '  - %s: %s\n' "Persistence Requirements" "Directories requiring named volumes, seed scripts, or migration init containers."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Production-parity compose.yaml with healthchecks and isolated networks"
  printf '%s\n' "2. [ ] Optional compose.override.yaml or profiles for local hot-reload"
  printf '%s\n' "3. [ ] Documented .env.example with safe local defaults"
  printf '%s\n' "4. [ ] Verified cold-start test with docker compose down -v && docker compose up -d"
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac

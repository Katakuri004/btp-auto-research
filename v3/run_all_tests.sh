#!/usr/bin/env bash
set -euo pipefail

# Run every V3 pytest suite from repository root using the project virtual environment.
# Usage: bash v3/run_all_tests.sh
# Override pytest binary via: PYTEST=/path/to/pytest bash v3/run_all_tests.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
cd "${REPO_ROOT}"

if [[ -n "${PYTEST:-}" ]]; then
  PYTEST_BIN="${PYTEST}"
elif [[ -x "${REPO_ROOT}/../.venv/bin/pytest" ]]; then
  PYTEST_BIN="${REPO_ROOT}/../.venv/bin/pytest"
elif command -v pytest >/dev/null 2>&1; then
  PYTEST_BIN="$(command -v pytest)"
else
  echo "ERROR: pytest not found. Set PYTEST=/path/to/pytest." >&2
  exit 1
fi

SUITES=(
  "v3/stats"
  "v3/uncertainty"
  "v3/data"
  "v3/experiments/e04_registration"
  "v3/experiments/e05_e07_vision"
  "v3/experiments/e08_e09_e14_sim"
  "v3/experiments/e13_cleaning_rule"
)

START_ALL="$(date +%s)"
echo "Running all V3 pytest suites using: ${PYTEST_BIN}"
echo "Repository root: ${REPO_ROOT}"
echo "------------------------------------------------------------------------"

TOTAL_PASS=0
TOTAL_FAIL=0

for suite in "${SUITES[@]}"; do
  echo ""
  echo "=== SUITE: ${suite} ==="
  t0="$(date +%s)"
  set +e
  OUT="$("${PYTEST_BIN}" -q "${suite}" 2>&1)"
  RC=$?
  set -e
  t1="$(date +%s)"
  echo "${OUT}"
  echo "Elapsed: $((t1 - t0))s | Exit code: ${RC}"

  # Parse pytest summary line counts (e.g., "12 passed in 3.88s", "1 failed, 5 passed")
  P="$(echo "${OUT}" | grep -Eo '[0-9]+ passed' | tail -n 1 | awk '{print $1}' || true)"
  F="$(echo "${OUT}" | grep -Eo '[0-9]+ failed' | tail -n 1 | awk '{print $1}' || true)"
  TOTAL_PASS=$((TOTAL_PASS + ${P:-0}))
  TOTAL_FAIL=$((TOTAL_FAIL + ${F:-0}))

  if [[ ${RC} -ne 0 ]]; then
    echo "FAIL: ${suite} exited with status ${RC}" >&2
    exit "${RC}"
  fi
done

END_ALL="$(date +%s)"
echo ""
echo "------------------------------------------------------------------------"
echo "ALL V3 TEST SUITES PASSED: ${TOTAL_PASS} passed, ${TOTAL_FAIL} failed in $((END_ALL - START_ALL))s"

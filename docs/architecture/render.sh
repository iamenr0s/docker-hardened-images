#!/usr/bin/env bash
# Render every docs/architecture/*.mmd to SVG and PNG with a pinned mermaid-cli.
# Needs Node and a Chromium; set PUPPETEER_EXECUTABLE_PATH to use an installed one, and
# MMDC_NO_SANDBOX=1 only where the OS blocks Chromium's sandbox (local diagram sources only).
set -euo pipefail
cd "$(dirname "$0")"
MMDC="@mermaid-js/mermaid-cli@12.2.0"
cfg=$(mktemp)
trap 'rm -f "${cfg}"' EXIT
if [ "${MMDC_NO_SANDBOX:-}" = 1 ]; then echo '{"args":["--no-sandbox"]}' > "${cfg}"; else echo '{}' > "${cfg}"; fi
for f in *.mmd; do
  npx -y "${MMDC}" -q -p "${cfg}" -b white -i "${f}" -o "${f%.mmd}.svg"
  npx -y "${MMDC}" -q -p "${cfg}" -b white -s 2 -i "${f}" -o "${f%.mmd}.png"
  echo "rendered ${f%.mmd}"
done

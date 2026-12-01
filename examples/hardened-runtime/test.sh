#!/usr/bin/env bash
# Builds the example on the hardened micro image, runs it with a least-privilege configuration and
# checks, from outside the container, that the hardening holds. Exit 0 = every check passed.
# Usage: examples/hardened-runtime/test.sh            (ENGINE=docker to use Docker instead of podman)
set -euo pipefail

ENGINE="${ENGINE:-podman}"
HERE="$(cd "$(dirname "$0")" && pwd)"
IMAGE="localhost/hardened-runtime:test"
NAME="hardened-runtime-test-$$"
PORT="${PORT:-18080}"
DEBUG_IMAGE="quay.io/iamenr0s/debian-hardened:12-full@sha256:bd26f158eccbbbd20ce0f3ba6bcad33a618769e1267494ac96b2b47bf873acc7"
fails=0
pass() { echo "PASS  $*"; }
fail() { echo "FAIL  $*"; fails=$((fails + 1)); }
# shellcheck disable=SC2329  # invoked by the EXIT trap
cleanup() { "${ENGINE}" rm -f "${NAME}" >/dev/null 2>&1 || true; }
trap cleanup EXIT

echo "==> build (${ENGINE})"
"${ENGINE}" build -q -t "${IMAGE}" "${HERE}" >/dev/null

user=$("${ENGINE}" image inspect --format '{{.Config.User}}' "${IMAGE}")
if [ "${user}" = "65532:65532" ]; then pass "image user is ${user}"; else fail "image user is '${user}'"; fi

echo "==> run: read-only root, all capabilities dropped, no-new-privileges, non-root, tmpfs /tmp"
"${ENGINE}" run -d --name "${NAME}" \
  --read-only \
  --cap-drop=ALL \
  --security-opt=no-new-privileges \
  --user 65532:65532 \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=16m \
  --memory 64m --pids-limit 64 \
  -p "127.0.0.1:${PORT}:8080" \
  "${IMAGE}" >/dev/null

for _ in $(seq 1 50); do
  curl -fsS "http://127.0.0.1:${PORT}/healthz" >/dev/null 2>&1 && break
  sleep 0.2
done
if curl -fsS "http://127.0.0.1:${PORT}/healthz" >/dev/null; then
  pass "service answers /healthz"
else
  fail "service did not start: $("${ENGINE}" logs "${NAME}" 2>&1 | tail -3)"
fi

info=$(curl -fsS "http://127.0.0.1:${PORT}/info")
echo "    /info: ${info}"
check() { # <jq filter that must be true> <description>
  if jq -e "$1" >/dev/null <<<"${info}"; then pass "$2"; else fail "$2 ($(jq -c "$1" <<<"${info}"))"; fi
}
check '.uid == 65532 and .gid == 65532' "process runs as 65532:65532"
check '.cap_eff == "0000000000000000"' "no effective capabilities"
check '.cap_bnd == "0000000000000000"' "empty capability bounding set"
check '.no_new_privs == "1"' "no_new_privs is set"
check '.root_writable == false' "root filesystem is read-only"
check '.tmp_writable == true' "/tmp (tmpfs) is writable"
check '.system_certs > 0' "system CA bundle is present and parses"
check '.libc | startswith("2.")' "dynamically linked glibc loads"
check '.shell_available == false' "no shell in the image"

if "${ENGINE}" exec "${NAME}" /usr/local/bin/app -check >/dev/null; then pass "exec health probe works without a shell"; else fail "exec health probe"; fi
if "${ENGINE}" exec "${NAME}" /bin/sh -c true >/dev/null 2>&1; then fail "a shell could be executed"; else pass "exec /bin/sh is impossible"; fi

echo "==> troubleshooting without a shell: ephemeral debug container sharing the PID namespace"
if dbg=$("${ENGINE}" run --rm --pid "container:${NAME}" --user 65532:65532 --cap-drop=ALL --read-only \
    --security-opt=no-new-privileges "${DEBUG_IMAGE}" cat /proc/1/status 2>&1) && grep -q '^Name:[[:space:]]*app' <<<"${dbg}"; then
  pass "debug container sees the app process (Name: app, $(grep '^Uid' <<<"${dbg}" | tr -s '\t ' ' '))"
else
  fail "debug container: ${dbg}"
fi

echo
[ "${fails}" -eq 0 ] && echo "all checks passed" || echo "${fails} check(s) failed"
exit "$(( fails > 0 ))"

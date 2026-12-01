#!/usr/bin/env bash
# Reproducibility check: two controlled, cache-free local builds of one image with identical inputs
# (Dockerfile + scripts, snapshot pin, bootstrap base image by digest, architecture, build args,
# SOURCE_DATE_EPOCH), then a level-by-level comparison with benchmarks/repro_compare.py, also
# against the published image. See docs/REPRODUCIBILITY.md.
#
# Usage: benchmarks/repro.sh <distro> <version> <full|micro> <new out dir> [--rewrite-timestamp]
# Needs: podman (buildah), crane, python3; syft optional (package comparison).
# ENGINE="sudo podman" for deb-family images: debootstrap creates device nodes (mknod), which a
# rootless user namespace cannot do. Only the engine runs privileged; the comparison does not.
set -euo pipefail
read -r -a ENGINE <<<"${ENGINE:-podman}"

DISTRO="${1:?distro}"; VERSION_DIR="${2:?version}"; FLAVOR="${3:?full|micro}"; OUT="${4:?out dir}"
REWRITE="${5:-}"
case "${REWRITE}" in ""|--rewrite-timestamp) ;; *) echo "unknown option ${REWRITE}" >&2; exit 2 ;; esac
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="${ROOT}/images/${DISTRO}/${VERSION_DIR}/env"
[ -f "${ENV_FILE}" ] || { echo "no ${ENV_FILE}" >&2; exit 2; }
[ ! -e "${OUT}" ] || { echo "${OUT} exists" >&2; exit 2; }
mkdir -p "${OUT}"

SUITE=""; SNAPSHOT=""
# shellcheck disable=SC1090  # path validated above; env files are repository content
source "${ENV_FILE}"
EPOCH_ARGS=()
if [ -n "${SNAPSHOT}" ]; then
  EPOCH=$(date -u -d "${SNAPSHOT:0:8} ${SNAPSHOT:9:2}:${SNAPSHOT:11:2}:${SNAPSHOT:13:2}" +%s)
  EPOCH_ARGS=(--source-date-epoch "${EPOCH}")   # what release.yml exports as SOURCE_DATE_EPOCH
else
  EPOCH=""
  echo "note: ${DISTRO} ${VERSION_DIR} has no SNAPSHOT pin; packages come from live mirrors" >&2
fi

# Pin the bootstrap base image (first FROM) to one digest for both builds.
from=$(grep -m1 -E '^FROM ' "${ROOT}/images/${DISTRO}/Dockerfile" | awk '{print $2}')
# shellcheck disable=SC2016  # envsubst takes the literal variable names
base=$(SUITE="${SUITE}" VERSION="${VERSION}" envsubst '${SUITE} ${VERSION}' <<<"${from}")
case "${base}" in */*) ;; *) base="docker.io/library/${base}" ;; esac
"${ENGINE[@]}" pull -q --platform linux/amd64 "${base}" >/dev/null
base_digest=$(crane digest --platform linux/amd64 "${base}")

{
  echo "distro=${DISTRO} version=${VERSION_DIR} flavor=${FLAVOR} arch=linux/amd64"
  echo "suite=${SUITE} snapshot=${SNAPSHOT:-none} source_date_epoch=${EPOCH:-none} rewrite_timestamp=${REWRITE:-no}"
  echo "bootstrap_base=${base}@${base_digest}"
  echo "git_commit=$(git -C "${ROOT}" rev-parse HEAD) dirty=$(git -C "${ROOT}" status --porcelain -- images | wc -l)"
  echo "images_tree_sha256=$(cd "${ROOT}" && find images -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -d' ' -f1)"
  echo "engine=${ENGINE[*]}"; "${ENGINE[@]}" --version
} | tee "${OUT}/inputs.txt"

for n in a b; do
  echo "==> build ${n} $(date -u +%H:%M:%S)"
  start=$(date +%s)
  # host network and CAP_MKNOD (debootstrap creates device nodes) match Docker/BuildKit's
  # defaults for RUN steps; neither changes what ends up in the image
  "${ENGINE[@]}" build --no-cache --pull=never --network host --cap-add MKNOD --platform linux/amd64 --target "${FLAVOR}" \
    --build-arg SUITE="${SUITE}" --build-arg VERSION="${VERSION}" --build-arg SNAPSHOT="${SNAPSHOT}" \
    "${EPOCH_ARGS[@]}" ${REWRITE:+"${REWRITE}"} \
    -f "${ROOT}/images/${DISTRO}/Dockerfile" -t "localhost/repro-${DISTRO}-${VERSION_DIR}-${FLAVOR}:${n}" \
    "${ROOT}/images" > "${OUT}/build-${n}.log" 2>&1
  echo "    built in $(( $(date +%s) - start ))s"
  "${ENGINE[@]}" push -q "localhost/repro-${DISTRO}-${VERSION_DIR}-${FLAVOR}:${n}" "oci:${OUT}/${n}"
  [ "${ENGINE[0]}" != sudo ] || sudo chown -R "$(id -u):$(id -g)" "${OUT}/${n}"
done

published="quay.io/iamenr0s/${DISTRO}-hardened:${VERSION_DIR}-${FLAVOR}"
echo "==> published ${published} ($(crane digest "${published}"))" | tee -a "${OUT}/inputs.txt"
crane pull --format oci --platform linux/amd64 "${published}" "${OUT}/published"
echo "published config.created=$(crane config --platform linux/amd64 "${published}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("created"))')" | tee -a "${OUT}/inputs.txt"

python3 "${ROOT}/benchmarks/repro_compare.py" "${OUT}/a" "${OUT}/b" "${OUT}/published" --json "${OUT}/compare.json" | tee "${OUT}/compare.txt"

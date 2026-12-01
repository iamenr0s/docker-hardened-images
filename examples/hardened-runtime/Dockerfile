# Multi-stage build: compile with the official Go image (Debian 12 "bookworm", glibc 2.36), run on
# the hardened Debian 12 micro image (same glibc, no shell, no package manager, user 65532).
# Both images are pinned by digest; update the digests deliberately (see README.md).
ARG BUILDER=docker.io/library/golang:1.27-bookworm@sha256:ce59b41415e2524ae99926fe1f37ce48ba8c194dcbd2a56a65436cdcefa2bd34
ARG RUNTIME=quay.io/iamenr0s/debian-hardened:12-micro@sha256:ffc14911a22dc6ab6a45acd353db94acf76c482c6c972866b108e8356e7f6832

FROM ${BUILDER} AS build
WORKDIR /src
COPY go.mod main.go ./
# cgo on purpose: the binary links glibc dynamically, which proves the runtime image provides it
RUN CGO_ENABLED=1 go build -trimpath -buildvcs=false -ldflags="-s -w" -o /out/app .

FROM ${RUNTIME}
COPY --from=build /out/app /usr/local/bin/app
# already the image default; repeated so the intent survives a base-image change
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/app"]

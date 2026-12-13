# syntax=docker/dockerfile:1

ARG UBUNTU_VERSION=26.04
FROM ubuntu:${UBUNTU_VERSION}

# Basics plus a C/C++ toolchain; language toolchains are added here as they are supported.
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        curl \
        git \
        python3 \
        xz-utils \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /uvx /usr/local/bin/

# The toolchains are read-only here; CARGO_HOME (registry, crates) is redirected into the repo at runtime.
ARG RUST_TOOLCHAIN=stable
ENV RUSTUP_HOME=/opt/rustup
ENV PATH=/opt/cargo/bin:$PATH
RUN set -eux; \
    case "$(dpkg --print-architecture)" in \
        amd64) triple=x86_64-unknown-linux-gnu ;; \
        arm64) triple=aarch64-unknown-linux-gnu ;; \
        *) echo "unsupported architecture" >&2; exit 1 ;; \
    esac; \
    url="https://static.rust-lang.org/rustup/dist/$triple/rustup-init"; \
    curl --proto '=https' --tlsv1.2 -fsSL -o /tmp/rustup-init "$url"; \
    echo "$(curl --proto '=https' --tlsv1.2 -fsSL "$url.sha256" | cut -d' ' -f1)  /tmp/rustup-init" | sha256sum -c -; \
    chmod +x /tmp/rustup-init; \
    CARGO_HOME=/opt/cargo /tmp/rustup-init -y --no-modify-path --profile minimal --default-toolchain "$RUST_TOOLCHAIN"; \
    rm /tmp/rustup-init

# Update the checksums (from the GitHub release's asset digests) together with the version.
RUN set -eux; \
    version=0.15.1; \
    case "$(dpkg --print-architecture)" in \
        amd64) triple=x86_64-unknown-linux-musl; sha256=a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c ;; \
        arm64) triple=aarch64-unknown-linux-musl; sha256=5aa8d74a3d906e60ea12a66ac2f37f8eef1b14cbad7182a745e393a10c23dcee ;; \
        *) echo "unsupported architecture" >&2; exit 1 ;; \
    esac; \
    curl --proto '=https' --tlsv1.2 -fsSL -o /tmp/typst.tar.xz \
        "https://github.com/typst/typst/releases/download/v${version}/typst-${triple}.tar.xz"; \
    echo "$sha256  /tmp/typst.tar.xz" | sha256sum -c -; \
    tar -xJf /tmp/typst.tar.xz -C /usr/local/bin --strip-components=1 "typst-${triple}/typst"; \
    rm /tmp/typst.tar.xz

# Dependencies first so that source changes don't invalidate this layer.
WORKDIR /build
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    UV_PROJECT_ENVIRONMENT=/opt/polyglot UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy \
    uv sync --locked --no-dev --no-install-project

COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    UV_PROJECT_ENVIRONMENT=/opt/polyglot UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy \
    uv sync --locked --no-dev --no-editable \
    && rm -rf /build

ENV PATH=/opt/polyglot/bin:$PATH

# `polyglot init` pins this image reference into the generated wrapper.
ARG POLYGLOT_IMAGE=polyglot:dev
ENV POLYGLOT_IMAGE=$POLYGLOT_IMAGE

# The ubuntu user (uid 1000) ships with the base image.
# Its home is 0750 by default, which blocks absolute paths into the repo mount for other uids.
RUN chmod 0755 /home/ubuntu && install -d -o ubuntu -g ubuntu /home/ubuntu/repo

USER ubuntu
WORKDIR /home/ubuntu/repo

ENTRYPOINT ["polyglot"]

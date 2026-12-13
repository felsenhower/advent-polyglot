# syntax=docker/dockerfile:1
# Generated from Dockerfile.m4 by `make docker/Dockerfile`; do not edit the output.
m4_changequote(`<<', `>>')m4_dnl

ARG UBUNTU_VERSION=26.04
FROM ubuntu:${UBUNTU_VERSION}

# Tools shared by all languages (and by the tool itself); language-specific ones go into their own .m4 file.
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

m4_include(rust.Dockerfile.m4)
m4_include(typst.Dockerfile.m4)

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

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
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.13.14 /uv /uvx /usr/local/bin/

# The ubuntu user (uid 1000) ships with the base image.
RUN install -d -o ubuntu -g ubuntu /home/ubuntu/repo

USER ubuntu
WORKDIR /home/ubuntu/repo

CMD ["bash"]

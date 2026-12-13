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

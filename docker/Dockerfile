# Image for "Fuzzy Data Matching with SQL". Run me when: building the image (use exercises/container.py or the commands in docker/README.md).
#
# Build from the repository root, which is the build context:
#   docker build -f docker/Dockerfile --target exercises -t fuzzy:exercises .
#   docker build -f docker/Dockerfile --target book      -t fuzzy:book .
#
# Targets:
#   exercises  Python, the duckdb Python package, the duckdb command line program, the notebook packages.
#   book       exercises plus pandoc, WeasyPrint, fonts and poppler-utils (PDF text tool).

# Pinned by tag and by digest of the multi-architecture index.
FROM python:3.12.16-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS exercises

# The duckdb command line program, version and checksum pinned (checksums are of the .gz files).
ARG DUCKDB_CLI_VERSION=1.5.6
ARG DUCKDB_CLI_SHA256_AMD64=cce2687a38681db644c248198b99ecd86170ff47e324c5f33e50c0042f142839
ARG DUCKDB_CLI_SHA256_ARM64=1af0541e649a3ae34eb20eec2ca564308bf0e8993e5d6dba6be77bfb289a2718

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    LANG=C.UTF-8 \
    HOME=/home/reader

RUN set -eu; \
    arch="$(dpkg --print-architecture)"; \
    case "$arch" in \
        amd64) sum="$DUCKDB_CLI_SHA256_AMD64" ;; \
        arm64) sum="$DUCKDB_CLI_SHA256_ARM64" ;; \
        *) echo "unsupported architecture: $arch" >&2; exit 1 ;; \
    esac; \
    url="https://github.com/duckdb/duckdb/releases/download/v${DUCKDB_CLI_VERSION}/duckdb_cli-linux-${arch}.gz"; \
    python3 -c "import sys, urllib.request; urllib.request.urlretrieve(sys.argv[1], '/tmp/duckdb.gz')" "$url"; \
    echo "${sum}  /tmp/duckdb.gz" | sha256sum -c -; \
    gunzip -c /tmp/duckdb.gz > /usr/local/bin/duckdb; \
    chmod 755 /usr/local/bin/duckdb; \
    rm /tmp/duckdb.gz; \
    duckdb --version

COPY docker/requirements.txt /tmp/requirements.txt
RUN python3 -m pip install --root-user-action=ignore -r /tmp/requirements.txt && rm /tmp/requirements.txt

# The user for readers. Any other user id also works: /home/reader and /work are open for writing.
RUN useradd --create-home --uid 1000 --shell /bin/bash reader \
    && mkdir -p /work /opt/fuzzy \
    && chmod 1777 /work \
    && chmod 0777 /home/reader

COPY docker/entrypoint.sh docker/fuzzy-reset docker/fuzzy-check /usr/local/bin/
RUN chmod 755 /usr/local/bin/entrypoint.sh /usr/local/bin/fuzzy-reset /usr/local/bin/fuzzy-check \
    && mv /usr/local/bin/entrypoint.sh /usr/local/bin/fuzzy-entry

# A copy of the repository. A container that mounts a checkout over /opt/fuzzy uses the mounted files instead.
COPY . /opt/fuzzy

USER reader
WORKDIR /work
ENTRYPOINT ["fuzzy-entry"]
CMD ["bash"]


FROM exercises AS book
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        pandoc \
        poppler-utils \
        fonts-dejavu \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz-subset0 \
        shared-mime-info \
    && rm -rf /var/lib/apt/lists/*
COPY docker/requirements-book.txt /tmp/requirements-book.txt
RUN python3 -m pip install --root-user-action=ignore -r /tmp/requirements-book.txt && rm /tmp/requirements-book.txt
USER reader

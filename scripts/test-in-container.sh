#!/bin/sh

set -eu

image=$1
platform=$2
workspace=$3

command=$(cat <<'EOF'
    if command -v apk > /dev/null; then
        apk add --no-cache build-base ca-certificates curl
    else
        apt-get update
        apt-get install -y --no-install-recommends build-essential ca-certificates curl
    fi
    curl --proto =https --tlsv1.2 -LsSf "https://astral.sh/uv/$UV_VERSION/install.sh" | sh
    export PATH=$PATH:$HOME/.local/bin
    uvx nox -s test_wheels --error-on-missing-interpreters
EOF
)

docker \
    run \
    --rm \
    -e UV_CACHE_DIR=/work/.uv_cache \
    -e UV_PYTHON_INSTALL_DIR=/work/.uv_python \
    -e UV_PYTHON_PREFERENCE=only-managed \
    -e UV_VERSION \
    -v "$workspace":/work \
    -w /work \
    --platform "$platform" \
    "$image" \
    sh -e -c "$command"

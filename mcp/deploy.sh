#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

REGISTRY=${REGISTRY:-}
IMAGE_NAME=${IMAGE_NAME:-kyc-ai-agent}
IMAGE_TAG=${IMAGE_TAG:-latest}

if [[ -z "$REGISTRY" ]]; then
  echo "REGISTRY must be set, e.g. docker.io/myorg"
  exit 1
fi

FULL_NAME="$REGISTRY/$IMAGE_NAME:$IMAGE_TAG"

if [[ ! -f ../Dockerfile ]]; then
  echo "Dockerfile not found in project root. Run this script from mcp/ or adjust the path."
  exit 1
fi

echo "Building image $FULL_NAME"
docker build -t "$FULL_NAME" ..

echo "Pushing image $FULL_NAME"
docker push "$FULL_NAME"

echo "Done."

#!/usr/bin/env bash
# Run the .NET 10 SDK from the official container image, so the host needs no SDK.
# Usage: scripts/dotnet.sh <dotnet arguments>   e.g. scripts/dotnet.sh test
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
image="${DOTNET_SDK_IMAGE:-mcr.microsoft.com/dotnet/sdk:10.0}"
mkdir -p "$root/.cache/nuget" "$root/.cache/home"
exec docker run --rm \
  --user "$(id -u):$(id -g)" \
  -e HOME=/src/.cache/home -e DOTNET_CLI_HOME=/src/.cache/home \
  -e NUGET_PACKAGES=/src/.cache/nuget \
  -e DOTNET_CLI_TELEMETRY_OPTOUT=1 -e DOTNET_NOLOGO=1 \
  -v "$root":/src -w /src \
  "$image" dotnet "$@"

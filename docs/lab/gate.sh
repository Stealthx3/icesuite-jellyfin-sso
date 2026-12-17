#!/usr/bin/env bash
# P2 gate in the lab guest: Jellyfin 10.11 + original plug-in, then the same data on Jellyfin 12 + this fork.
# Usage (in the guest, from the repository root): docs/lab/gate.sh <setup|before|upgrade|after|all|down>
# Needs in ~/lab-inputs/: the IceSuite theme JAR and upstream-4.0.0.4-src.tar (copied in by the host).
set -euo pipefail
cd "$(dirname "$0")"
INPUTS="$HOME/lab-inputs"
JF_OLD="${JF_OLD:-jellyfin/jellyfin:10.11.11}"
JF_NEW="${JF_NEW:-jellyfin/jellyfin:12.4}"
SDK9=mcr.microsoft.com/dotnet/sdk:9.0
SDK10=mcr.microsoft.com/dotnet/sdk:10.0
dc() { sudo JELLYFIN_IMAGE="$JELLYFIN_IMAGE" docker compose --env-file .env "$@"; }
rand() { openssl rand -hex 24; }

setup() {
  if [ ! -f .env ]; then
    { echo "LAB_HOST=$(hostname -I | awk '{print $1}')"
      echo "KC_ADMIN_PASSWORD=$(rand)"; echo "JF_CLIENT_SECRET=$(rand)"; echo "LAB_USER_PASSWORD=$(rand)"
      echo "JF_ADMIN_PASSWORD=$(rand)"; echo "LAB_LOCAL_PASSWORD=$(rand)"; } > .env
    chmod 600 .env
  fi
  cp "$INPUTS"/icesuite-keycloak-theme-*.jar keycloak/
  mkdir -p plugins/upstream plugins/fork out/upstream-src
  tar -xf "$INPUTS/upstream-4.0.0.4-src.tar" -C out/upstream-src
  # Build both plug-ins in the official SDK containers.
  sudo docker run --rm -v "$PWD/out/upstream-src":/src -w /src "$SDK9" \
    dotnet publish SSO-Auth/SSO-Auth.csproj -c Release -o /src/publish >/dev/null
  sudo docker run --rm -v "$PWD/../..":/src -w /src "$SDK10" \
    dotnet publish SSO-Auth/SSO-Auth.csproj -c Release -o /src/docs/lab/out/fork-publish >/dev/null
  for f in SSO-Auth.dll Duende.IdentityModel.OidcClient.dll Duende.IdentityModel.dll; do
    sudo cp out/upstream-src/publish/$f plugins/upstream/; sudo cp out/fork-publish/$f plugins/fork/
  done
  sudo chown -R "$(id -u):$(id -g)" plugins out
  sha256sum plugins/*/SSO-Auth.dll | tee out/plugin-sha256.txt
}

before() {
  JELLYFIN_IMAGE="$JF_OLD"
  dc up -d --build keycloak jellyfin
  sleep 20
  dc cp plugins/upstream/. jellyfin:/config/plugins/SSO-Auth_4.0.0.4/
  dc restart jellyfin
  python3 gate.py before
  dc cp jellyfin:/config/plugins/configurations/SSO-Auth.xml out/original-SSO-Auth.xml
  sha256sum out/original-SSO-Auth.xml | tee out/original-sha256.txt
}

upgrade() {
  JELLYFIN_IMAGE="$JF_OLD"
  dc stop jellyfin
  dc rm -f jellyfin
  JELLYFIN_IMAGE="$JF_NEW"
  dc run --rm --no-deps --entrypoint sh jellyfin -c 'rm -rf /config/plugins/SSO-Auth_4.0.0.4'
  dc create jellyfin
  dc cp plugins/fork/. jellyfin:/config/plugins/SSO-Auth_6.0.0.0/
  dc up -d jellyfin
}

after() {
  JELLYFIN_IMAGE="$JF_NEW"
  python3 gate.py after || status=$?
  dc cp jellyfin:/config/plugins/configurations/SSO-Auth.xml out/after-SSO-Auth.xml
  dc logs jellyfin > out/jellyfin-12.log 2>&1
  grep -o '\[SSO Audit\][^:]*' out/jellyfin-12.log | sort | uniq -c | tee out/audit-lines.txt || true
  sudo docker image ls --digests | grep -E 'jellyfin|keycloak|dotnet' > out/images.txt || true
  exit "${status:-0}"
}

down() { JELLYFIN_IMAGE="$JF_NEW"; dc down -v; }

case "${1:-}" in
  setup) setup ;; before) before ;; upgrade) upgrade ;; after) after ;; down) down ;;
  all) setup; before; upgrade; after ;;
  *) sed -n 2,4p "$0"; exit 2 ;;
esac

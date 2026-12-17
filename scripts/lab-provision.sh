#!/usr/bin/env bash
# Provision the lab guest for the P2 gate: Docker and Compose from Debian's own repository, python3, openssl.
# Idempotent. Run in the guest: scripts/lab.sh run scripts/lab-provision.sh
set -euo pipefail
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io docker-compose python3 openssl ca-certificates >/dev/null
sudo systemctl enable --now docker >/dev/null
sudo docker compose version

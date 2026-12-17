# Lab — icesuite-jellyfin-sso
_Standard: VM-LAB-STANDARD v1.4 (vendored in `docs/standards/`) · Created 2026-12-17_

## Host (from lab.sh doctor)
- Pool: `VMDisks` (`LAB_POOL=VMDisks` in `lab.env`) · Base: `lab-base-debian13.qcow2` · Network: default (NAT)
- Host: meets requirements. Real values, if ever needed, go in git-ignored `docs/LAB.local.md`.

## Guest decision (§2)
| Role | Kind | Rule | Note |
|---|---|---|---|
| main | vm | 2 | Docker Compose (Keycloak and two Jellyfin versions); snapshots between gate runs |

## Guests (watch in virt-manager → QEMU/KVM)
| Guest | Kind | Base | vCPU/RAM/disk | Purpose | Snapshots |
|---|---|---|---|---|---|
| lab-jfsso-main | vm | lab-base-debian13 | 4 / 6 GB / 30 GB | P2 gate: Keycloak 26.8.2 with the IceSuite theme, Jellyfin 10.11 then 12.x | `provisioned` |

## Provisioning
- `scripts/lab-provision.sh`: Docker and Compose from Debian's repository, python3, openssl.
- Images, all official: `quay.io/keycloak/keycloak:26.8.2`, `jellyfin/jellyfin:10.11.11`, `jellyfin/jellyfin:12.4`,
  `mcr.microsoft.com/dotnet/sdk:9.0` (builds the original plug-in) and `:10.0` (builds this fork).
- Inputs copied into the guest's `~/lab-inputs/` by the host: the theme JAR built from a copy of the private theme
  repository (never committed here), and `git archive main` of this repository (the original 4.0.0.4 source).

## Commands
- Gate: `scripts/lab.sh run docs/lab/gate.sh all`, then `docs/lab/gate.sh down`.
- Unit tests (host, no services): `scripts/dotnet.sh test`.

## Host exceptions
- none

## Log

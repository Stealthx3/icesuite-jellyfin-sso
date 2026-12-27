# Usage Plan — icesuite-jellyfin-sso

_Standard: TOKEN-USAGE-OPTIMIZATION-STANDARD v1.3 (vendored in `docs/standards/`) · Created 2026-12-17_
_Plan: per the suite plan (account reads Ultra; flagged to the owner 17 Dec) · weekly reset Wednesday about 21:00 Pacific · project share of weekly limit ≈80%_

No Fable, no usage credits, no API keys. Checkpoint (handoff note below, then stop) if the weekly
limit passes 75% or the 5-hour window passes 80%.

## Routing (A)

Project default effort (`.claude/settings.json` → `effortLevel`): medium

| Task type                                       | Tier             | Effort | Why                                                                          |
| ----------------------------------------------- | ---------------- | ------ | ---------------------------------------------------------------------------- |
| Planning, decisions, reviews, audits            | opus             | high   | the plug-in ID, settings format and password seal are expensive to get wrong |
| Executing planned port work (C#, tests, docs)   | opus             | medium | this session's model; the plan is already written                            |
| Mechanical steps (renames, config edits, scans) | opus             | low    | no judgement needed                                                          |
| Locating code, reading upstream or K0lin's fork | haiku (`scout`)  | low    | read-only, conclusion only                                                   |
| Running unit tests                              | haiku (`runner`) | low    | totals and failures only                                                     |
| Lab gate runs                                   | opus             | medium | scripted in `docs/lab/gate.sh`; only failures need thought                   |

## Agents (B)

| Agent  | Model | Effort | Tools            | Used for                                          |
| ------ | ----- | ------ | ---------------- | ------------------------------------------------- |
| scout  | haiku | low    | Read, Grep, Glob | locate code, compare with upstream / K0lin's fork |
| runner | haiku | low    | Bash             | `scripts/dotnet.sh test`, return failures only    |

Definitions: `.claude/agents/scout.md`, `.claude/agents/runner.md`. Each gets the usage rules with its own scope.

## Tools (C)

| Tool              | Path                                       | Scope                                            | Replaces                                                        |
| ----------------- | ------------------------------------------ | ------------------------------------------------ | --------------------------------------------------------------- |
| dotnet.sh         | scripts/dotnet.sh                          | project                                          | installing .NET on the host; runs the official SDK 10 container |
| lab.sh            | scripts/lab.sh                             | shared (VM Lab Standard v1.4 copy, kept per D13) | hand-run virsh/virt-install                                     |
| gate.sh / gate.py | docs/lab/                                  | project                                          | the P2 gate's manual Jellyfin + Keycloak checks                 |
| pii-scan          | icesuite-devkit 1.1.0 `tools/pii-scan.mjs` | shared                                           | manual PII review before publishing                             |

Candidates to watch: a SAML sign-in check in `gate.py` (now covered by unit tests only); a browser run of the SSO flow.

## Pacing (D)

One session per 5-hour window (§6.1); no back-to-back L sessions; heavy/high-effort sessions early in the week.

| Session     | Covers                                                                                 | Size | Checkpoint                                                      |
| ----------- | -------------------------------------------------------------------------------------- | ---- | --------------------------------------------------------------- |
| 1 (17 Dec)  | Plan, retarget, both fixes, settings test, P2 lab gate                                 | L    | evidence committed (`aa0a728`); gate parked (SITTING-QUEUE #39) |
| 1b (17 Dec) | Usage plan, effort setting, full-tree PII scan, lab.sh decision                        | S    | committed on `chore/usage-pii`                                  |
| 2           | After the owner passes P2 and names the repository (#39, #40): publish prep, image URL | S    | owner's call                                                    |

## Context (E)

- Never read by default: `.cache/`, `TestResults/`, `**/bin/`, `**/obj/`, `flake.lock`, `SSO-Auth/Views/jellyfin-apiClient.esm.min.js`, `img/`, `docs/standards/` (search them instead)
- On-demand docs: `docs/PLAN.md`, `docs/DECISIONS.md`, `docs/LAB.md`, `docs/lab/EVIDENCE-2026-12-17.md`, `docs/UPGRADING.md`
- CLAUDE.md line budget: 60 (none yet)

## Log

- 2026-12-17 — Plan written; Opus, high for planning, medium for the port, low for mechanical steps. No slides.
- 2026-12-17 — Rewritten to the §9 template; `effortLevel` medium set; `scout` and `runner` agents added. No slides.

## Handoff

Done: .NET 10 / Jellyfin 12 port, both K0lin fixes, settings compatibility, P2 lab gate (evidence in `docs/lab/`), usage plan, full-tree PII scan clean.
Next: nothing until the owner answers SITTING-QUEUE #39 (P2 gate) and #40 (public name and repository).
Open: build.yaml `imageUrl` still points at upstream's logo; `lab-jfsso-main` is shut down with its `provisioned` snapshot.

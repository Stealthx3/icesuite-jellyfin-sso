# Decision log

Owner decisions are marked **owner**. Everything else is a reversible choice made on a recommendation
(owner's rule of 16 Dec 2026: no approval questions), with the owner's veto open.

| # | Date | Decision | By | Why |
| --- | --- | --- | --- | --- |
| D1 | 2026-11-29 | IceSuite forks `9p4/jellyfin-plugin-sso` itself and maintains it; keeps the plug-in's ID and settings format; ports fixes from the active community forks with credit; GPL-3.0 as the original | **owner** | icesuite-server plan, Decisions |
| D2 | 2026-11-29 | The fork is public on GitHub under GPL-3.0 once the owner creates the repository | **owner** | icesuite-server plan |
| D3 | 2026-12-17 | Hard fork from upstream's final commit `f1e157b` (4.0.0.4). `main` stays there; work goes on `port/net10-jf12` | session | Upstream is archived; nothing to track |
| D4 | 2026-12-17 | Keep the plug-in GUID, the name `SSO-Auth`, the `Jellyfin.Plugin.SSO_Auth` namespace and the `SSOController` class name | session | Jellyfin stores the controller's full type name on every SSO user as its authentication provider id, and the plug-in's settings file is named after the assembly; renaming either breaks existing installs |
| D5 | 2026-12-17 | Port only K0lin's two Jellyfin 12 fixes now (`d291b1c` linking header and retarget; `ef4c1cd` password seal), adapted to upstream's code; the rest of K0lin's 5.x goes on forkkit's `watch` list | session | Smallest change that meets P2; keeps the diff from upstream reviewable |
| D6 | 2026-12-17 | The linking page sends only the current `Authorization` header (no legacy fallback in our own page); the bundled API client sends both, as K0lin's does | session | The fork targets Jellyfin 12.x only (master plan); the bundled client is a vendored file changed as little as possible |
| D7 | 2026-12-17 | Version `6.0.0.0` | session | Above both upstream (4.x) and K0lin (5.x), so a server moving from either fork sees an upgrade; same plug-in ID means Jellyfin compares versions |
| D8 | 2026-12-17 | Tests use xUnit v3 and NSubstitute, as K0lin's do | session | K0lin's tests port with little change |
| D9 | 2026-12-17 | Unit tests run on the host in the official `mcr.microsoft.com/dotnet/sdk:10.0` container; service tests run in a lab guest | session | No .NET SDK on the host; the brief allows unit tests without services on the host |
| D10 | 2026-12-17 | Leave the unused F# `Lib` project in place for now | session | Not needed for 12.x; removing it is a clean-up for later, kept out of the port's diff |
| D11 | 2026-12-17 | `build.yaml` owner set to `IceSuite`; image URL kept on upstream's archived logo until the public repository exists | session | The public name and repository are the owner's (parked) |
| D12 | 2026-12-17 | Build against Jellyfin 12.0.0 packages (`targetAbi` 12.0.0.0), the lowest 12.x, with runtime assets excluded; keep Duende OidcClient 6.0.1 for now | session | The lowest 12.x ABI loads on every 12.x server; Duende 7 is a separate upgrade for the watch list, not needed for 12.x |
| D13 | 2026-12-17 | Keep `scripts/lab.sh` as the VM Lab Standard v1.4 copy instead of pinning icesuite-devkit 1.1.0 with shims; devkit's audit reports it as a known retired copy, which is expected | session (owner may veto) | The P2 gate evidence was produced with this exact script, so it stays reproducible from the repository as committed; the lab is parked at the gate with no further runs planned; a public plug-in repository shouldn't need devkit (Node 22) just to reproduce the gate. Reversible: `icesuite init` then `init --shims` when lab work resumes |
| D14 | 2026-12-17 | Full-tree PII scan (devkit 1.1.0 `pii-scan`) passes through `.pii-redaction.json` allowances with reasons (upstream contacts, example claims, systemd unit names, version numbers, the stray word "and"), `pii-scan: allow` comments on three Jellyfin API routes in `docs/lab/gate.py`, and stripped metadata on five upstream images (pixels unchanged; all seven checked by eye) | session (owner may veto) | Make the scan pass before anything is published; no real personal data was found |

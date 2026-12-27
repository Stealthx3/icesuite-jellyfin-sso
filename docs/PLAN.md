# Plan: P2, IceSuite's SSO plug-in fork

Working name of this repository: `icesuite-jellyfin-sso` (the public name is parked for the owner).
Source plan: icesuite-server's component plan, phase P2 ("SSO fork"), moved early from weeks 7–8.
Everything is local; nothing goes to GitHub until the owner creates the repository.

## Scope (P2)

- A hard fork of `9p4/jellyfin-plugin-sso` from its final commit (`f1e157b`, "4.0.0.4").
- Moved to .NET 10 and Jellyfin 12.x.
- K0lin's two Jellyfin 12 fixes ported with credit:
  1. account linking sends the token in the current `Authorization` header (Jellyfin 12 turns the legacy
     `X-Emby-Authorization` header off by default);
  2. SSO-linked accounts can't be signed into with a password: every linked account holds an unguessable
     password, sealed at creation, at SSO login and by a start-up sweep.
- The plug-in ID, name, controller namespace and settings format kept, so existing settings and user links
  survive the switch.
- A Keycloak realm and client for Jellyfin, kept with placeholders in `docs/lab/`.

Not in scope: the plug-in template (P1), the deployment repository (P3), CI on GitHub, releases.

## Steps

| #   | Step                                                                              | Done when                                                                                                                                     |
| --- | --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Read the plan, upstream and K0lin's fork; write this plan and `DECISIONS.md`      | Both committed                                                                                                                                |
| 2   | Retarget to `net10.0`, Jellyfin 12.x packages, `targetAbi` 12; add a test project | Builds clean; tests pass in the .NET 10 SDK container                                                                                         |
| 3   | Port K0lin's linking-header fix                                                   | The linking page and bundled client send `Authorization`; a test checks the generated page                                                    |
| 4   | Port K0lin's password seal (creation, login, start-up sweep)                      | K0lin's tests for it, adapted, pass                                                                                                           |
| 5   | Settings compatibility                                                            | A settings file in the original plug-in's format deserialises unchanged and round-trips byte-for-byte in meaning; the plug-in ID is unchanged |
| 6   | Lab check (P2 gate evidence)                                                      | See the lab test plan below; evidence in `docs/lab/`                                                                                          |
| 7   | Park the P2 gate for the owner; report                                            | Gate in `SITTING-QUEUE.md`; report sent                                                                                                       |

## Test plan

**Unit tests (host, in the official .NET 10 SDK container; no services):**

- the sealer: seals only an account without a password, never overwrites one, rolls back a new account if
  the write fails (K0lin's tests, adapted);
- the start-up sweep: seals every linked account across OpenID and SAML providers, skips dangling links,
  idempotent, logs a count only (K0lin's tests, adapted);
- the minted password: hashed through Jellyfin's crypto provider, different each time;
- the linking page: uses `Authorization`, never `X-Emby-Authorization`;
- settings: a fixture in the original plug-in's XML format loads through `XmlSerializer` (what Jellyfin's
  `IXmlSerializer` uses) with every provider, option and canonical link intact, and writes back equivalent XML;
- identity: plug-in GUID `505ce9d1-d916-42fa-86ca-673ef241d7df`, name `SSO-Auth`, and the controller's full
  type name (stored on each SSO user as its authentication provider id) are unchanged.

**Lab (one guest, Jellyfin and Keycloak from official images):**

1. Jellyfin 10.11 with the original 4.0.0.4 plug-in, configured against Keycloak; a user signs in through
   SSO, which creates the account and its link. Save that settings file (the "original settings file").
2. Upgrade the same data to Jellyfin 12.x and swap in this fork's build.
3. Check: the settings file is unchanged on disk and loads in the admin page; the existing user signs in
   through Keycloak's IceSuite pages and lands on the same Jellyfin account (link survived); a new user is
   created and linked; a self-service link of an existing local account works (the `Authorization` fix);
   a password sign-in to each SSO-linked account is refused, including with an empty password.
4. Keycloak runs the IceSuite theme JAR built from the private theme repository (read-only).

## Assumptions (marked so the owner can veto)

- **A1:** upstream has no test project; "carry the tests across" means the fork starts its own test project,
  taking K0lin's tests for the ported fixes with credit.
- **A2:** only the two named fixes are ported now; K0lin's other 5.x work (redesigned UI, i18n, scope
  overrides, content-download permission, RBAC evaluator refactor) is out of P2 and goes to forkkit's
  `watch` list.
- **A3 (done 17 Dec):** the "original settings file" for the gate is one written by upstream 4.0.0.4 on Jellyfin 10.11,
  produced in the lab, plus a hand-made fixture of the same shape for unit tests.
- **A4:** Jellyfin 12's account-data migration from 10.11 is Jellyfin's own; the lab uses it as a real
  user would.

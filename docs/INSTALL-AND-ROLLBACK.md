# Installing the fork on a real server, and rolling back

For the first install on a real Jellyfin server, ahead of the first public release. That release waits for the
real-browser result from this install, recorded at the end of this page. Nothing here contains server details:
replace the placeholders with your own.

## What it needs

- **Jellyfin 12.x.** The fork is built against the lowest 12.x ABI (`targetAbi` 12.0.0.0, D12), and the gate ran
  on Jellyfin 12.4.0. It does not load on Jellyfin 10.x.
- **Upgrading Jellyfin to 12 is one-way.** Jellyfin migrates its database on the first start. The only way back to
  10.11 is to restore a backup taken before the upgrade.
- **The plug-in files.** Build them from `main` in the official SDK container (no .NET SDK needed on the host):

  ```sh
  docker run --rm -v "$PWD":/src -w /src mcr.microsoft.com/dotnet/sdk:10.0 \
    dotnet publish SSO-Auth/SSO-Auth.csproj -c Release -o /src/out/publish
  ```

  Three files go into the plug-in folder: `SSO-Auth.dll`, `Duende.IdentityModel.OidcClient.dll` and
  `Duende.IdentityModel.dll`. Note the SHA-256 of `SSO-Auth.dll` (`sha256sum out/publish/SSO-Auth.dll`) so the
  result below names the exact build.

## Before you start: back up

Stop Jellyfin first, so the database files are consistent. Then copy:

1. **Jellyfin's whole configuration and data folder.** In the official container this is the volume mounted at
   `/config`; in a package install it's `<jellyfin data dir>` and `<jellyfin config dir>`. This holds the
   database (users, passwords, the links), the server settings and the plug-ins.
2. **The SSO plug-in's settings file on its own:** `plugins/configurations/SSO-Auth.xml`. It's in the copy above,
   but a separate copy makes a plug-in-only rollback quick.
3. **The old plug-in folder:** `plugins/SSO-Auth_<version>`.
4. **If Jellyfin itself is being upgraded:** note the image tag or package version you're on now, so a full
   rollback can return to it.

## Keep a local administrator sign-in

At start-up, the fork gives every SSO-linked account without a stored password a random password that nobody
knows (see `UPGRADING.md`). Login routing doesn't change, but an administrator who has only ever signed in through
SSO, or with an empty password, would lose the password route.

Before installing:

- **Make sure at least one administrator account has its own real password and no SSO link.** Sign out, then sign
  in to it on Jellyfin's ordinary sign-in form (Manual login) to prove it works.
- Keep that password somewhere you can reach if the identity provider is down.
- If every administrator is SSO-linked, set one a real password first (Dashboard → Users → user → Password). An
  account that already has a password keeps it.

## Install

1. Stop Jellyfin and take the backup above.
2. If needed, upgrade Jellyfin to 12.x and start it once **without** the old SSO plug-in folder, so its migration
   runs on its own. Then stop it again.
3. Remove the old plug-in folder `plugins/SSO-Auth_<version>`, and create `plugins/SSO-Auth_6.0.0.0/` with the
   three files. The plug-in ID is unchanged, so the settings file and every link carry over.
4. Start Jellyfin.
5. Check:
   - Dashboard → Plugins lists SSO-Auth **6.0.0.0, Active**;
   - the log has at most one `[SSO Audit] Sealed <n> …` line, with a count and no names;
   - the local administrator from above can still sign in with its password.

## Roll back

- **Plug-in only (staying on Jellyfin 12):** stop Jellyfin, remove `plugins/SSO-Auth_6.0.0.0/`, put back
  `plugins/configurations/SSO-Auth.xml` from the backup if it changed, and start. The original plug-in (4.x)
  doesn't load on Jellyfin 12, so SSO sign-in stops until a 12.x build is installed. Accounts that were sealed keep
  their random password: give each user who needs password sign-in a real password from the Dashboard.
- **Everything (back to the Jellyfin you had):** stop Jellyfin, restore the whole configuration and data folder
  from the backup, return to the earlier image tag or package version, and start. Never start an older Jellyfin
  on data a newer one has migrated.

## The real-browser result (fill in after the install)

Record the result here, with no server names, addresses or account names. The first public release waits for it.

| Check                                                                                           | Result |
| ----------------------------------------------------------------------------------------------- | ------ |
| Jellyfin version, and the `SSO-Auth.dll` SHA-256 of the build installed                         |        |
| SSO sign-in through the identity provider in a real browser lands on the same account as before |        |
| Existing links survived (Dashboard → the user's linking page)                                   |        |
| The local administrator signs in with its password                                              |        |
| An SSO-linked account without a password can't sign in with an empty password                   |        |
| Self-service linking of a local account works (the linking page)                                |        |
| Anything unexpected in Jellyfin's log                                                           |        |
| Date, and who ran it                                                                            |        |

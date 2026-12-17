# Credits

This is IceSuite's fork of the Jellyfin SSO plug-in, licensed GPL-3.0 like the original.

- **Original plug-in:** [9p4/jellyfin-plugin-sso](https://github.com/9p4/jellyfin-plugin-sso) by 9p4 and its
  contributors, GPL-3.0. This fork starts from its final commit, `f1e157b` (version 4.0.0.4).
- **Jellyfin 12 fixes:** ported from [K0lin/jellyfin-plugin-sso](https://github.com/K0lin/jellyfin-plugin-sso)
  by K0lin and its contributors, GPL-3.0:
  - `d291b1c` "feat: add Jellyfin 12 support (.NET 10, modern Authorization header)": the retarget to
    .NET 10 and Jellyfin 12, and the `Authorization` header in the account-linking page and the bundled
    API client;
  - `ef4c1cd` "fix: seal password-less SSO accounts against empty-password login": `ProvisionedPassword`,
    `PasswordlessAccountSealer`, `PasswordlessLinkedAccountSweep`, its hosted service, `SsoAudit`,
    `PluginServiceRegistrator` and their tests, adapted to the original plug-in's controller.

Each ported file names its source commit at the top.

# Upgrading from the original plug-in (4.x) or K0lin's fork (5.x)

1. Upgrade Jellyfin to 12.x. This fork needs Jellyfin 12 and does not load on 10.x.
2. Remove the old plug-in's folder (`plugins/SSO-Auth_<version>`) and install this one. It has the same plug-in ID,
   so Jellyfin keeps the settings file (`plugins/configurations/SSO-Auth.xml`) and every user link as they are.
3. Start Jellyfin. Providers, options and links load unchanged.

## Behaviour change: SSO-linked accounts without a password

Jellyfin accepts the **empty password** on its ordinary sign-in form for any account that has no stored
password. At start-up this fork gives every SSO-linked account (any account in a provider's links, OpenID or
SAML) that has no stored password a random password that nobody knows. It does the same for such an account at
its next SSO sign-in.

**What stops working:** signing in to such an account by leaving the password box empty. That includes a
profile someone left without a password on purpose, such as a shared or child profile that also has an SSO link.

**What an administrator does instead**, for each affected account:

- sign in through SSO (the "Sign in with SSO" button, or the provider's start URL), or
- set the account a real password under Dashboard → Users → (user) → Password, or
- if the account shouldn't be reachable through SSO at all, remove its link (the user's linking page, or the
  admin API), then set or clear its password as wanted.

The start-up pass writes one line to Jellyfin's log when it seals anything, with a count and no account names:

```text
[SSO Audit] Sealed <n> SSO-linked account(s) that had no stored password: ...
```

Accounts that already have a password keep it, so a local account linked through the self-service page can still
sign in with its own password. Login routing is never changed.

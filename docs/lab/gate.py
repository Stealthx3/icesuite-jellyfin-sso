#!/usr/bin/env python3
"""P2 gate checks for IceSuite's SSO plug-in fork. Runs in the lab guest; standard library only.

  gate.py before   Jellyfin 10.11 + the original 4.0.0.4 plug-in: set up, sign users in, record state.
  gate.py after    Jellyfin 12.x + this fork, same data: check links, sign-in, password refusal, linking.

Reads docs/lab/.env (written by gate.sh). Writes results to docs/lab/out/ (git-ignored). Every value here is
a throwaway lab value generated in the guest; nothing is a real credential.
"""
import html
import http.cookiejar
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ENV = dict(line.strip().split("=", 1) for line in open(os.path.join(HERE, ".env")) if "=" in line and not line.startswith("#"))
HOST = ENV["LAB_HOST"]
JF = f"http://{HOST}:8096"
KC = f"http://{HOST}:8080"
PROVIDER = "keycloak"
CLIENT = 'MediaBrowser Client="IceSuite Lab", Device="gate", DeviceId="lab-gate-0001", Version="1.0"'

results = []


def check(name, ok, detail=""):
    results.append({"check": name, "pass": bool(ok), "detail": detail})
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


def note(name, detail):
    results.append({"check": name, "pass": True, "info": True, "detail": detail})
    print(f"INFO  {name}  {detail}")


def request(method, url, body=None, token=None, header="Authorization", opener=None, raw=False):
    data = None
    headers = {"Accept": "application/json"}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    auth = CLIENT + (f', Token="{token}"' if token else "")
    headers[header] = auth
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        resp = (opener or urllib.request.build_opener()).open(req, timeout=60)
        text = resp.read().decode()
        return resp.status, text if raw else (json.loads(text) if text.strip().startswith(("{", "[")) else text)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="replace")


def wait_for(url, seconds=300):
    deadline = time.time() + seconds
    while time.time() < deadline:
        try:
            # Jellyfin 12 serves an HTML "starting up" page with 200 while it migrates; wait for JSON.
            json.loads(urllib.request.urlopen(url, timeout=5).read())
            return True
        except Exception:
            # Includes 503 while Jellyfin is still loading.
            time.sleep(3)
    return False


def password_login(username, password):
    return request("POST", f"{JF}/Users/AuthenticateByName", {"Username": username, "Pw": password})  # pii-scan: allow (Jellyfin API route, not a home path)


def admin_token():
    status, body = password_login("lab-admin", ENV["JF_ADMIN_PASSWORD"])
    assert status == 200, f"admin login failed: {status} {body}"
    return body["AccessToken"]


def keycloak_sign_in(start_url, username):
    """Follow Jellyfin's SSO start through Keycloak's sign-in page; return (callback page HTML, login page HTML)."""
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    resp = opener.open(start_url, timeout=60)
    login_page = resp.read().decode()
    form = re.search(r'<form[^>]*action="([^"]+)"[^>]*method="post"', login_page, re.I) or re.search(
        r'<form[^>]*method="post"[^>]*action="([^"]+)"', login_page, re.I)
    assert form, "no sign-in form on Keycloak's page"
    action = html.unescape(form.group(1))
    fields = urllib.parse.urlencode({"username": username, "password": ENV["LAB_USER_PASSWORD"], "credentialId": ""}).encode()
    resp = opener.open(urllib.request.Request(action, data=fields, method="POST"), timeout=60)
    return resp.read().decode(), login_page


def sso_sign_in(username):
    page, login_page = keycloak_sign_in(f"{JF}/sso/OID/start/{PROVIDER}", username)
    data = re.search(r"var data = '([^']+)';", page)
    assert data, f"no state in the callback page for {username}"
    body = {"deviceId": "lab-gate-0001", "appName": "IceSuite Lab", "appVersion": "1.0", "deviceName": "gate", "data": data.group(1)}
    status, result = request("POST", f"{JF}/sso/OID/Auth/{PROVIDER}", body)
    return status, result, login_page


def themed(login_page):
    return "/login/icesuite/" in login_page


def save(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, indent=2)


def load(name):
    with open(os.path.join(OUT, name)) as f:
        return json.load(f)


def before():
    assert wait_for(f"{JF}/System/Info/Public") and wait_for(f"{KC}/realms/icesuite-lab/.well-known/openid-configuration")
    # Startup wizard and the admin account.
    request("POST", f"{JF}/Startup/Configuration", {"UICulture": "en-US", "MetadataCountryCode": "US", "PreferredMetadataLanguage": "en"})
    request("GET", f"{JF}/Startup/User")
    request("POST", f"{JF}/Startup/User", {"Name": "lab-admin", "Password": ENV["JF_ADMIN_PASSWORD"]})
    status, _ = request("POST", f"{JF}/Startup/Complete")
    check("before: startup wizard completed", status in (200, 204), str(status))
    token = admin_token()
    status, info = request("GET", f"{JF}/System/Info", token=token)
    check("before: server is Jellyfin 10.11", status == 200 and info["Version"].startswith("10.11"), info.get("Version", ""))
    status, plugins = request("GET", f"{JF}/Plugins", token=token)
    sso = [p for p in plugins if p["Id"].replace("-", "") == "505ce9d1d91642fa86ca673ef241d7df"]
    check("before: original plug-in 4.0.0.4 loaded", sso and sso[0]["Version"] == "4.0.0.4" and sso[0]["Status"] == "Active", json.dumps(sso))

    # The provider, set the way the original plug-in's admin page does.
    config = {
        "OidEndpoint": f"{KC}/realms/icesuite-lab", "OidClientId": "jellyfin", "OidSecret": ENV["JF_CLIENT_SECRET"],
        "Enabled": True, "EnableAuthorization": True, "EnableAllFolders": True, "EnabledFolders": [],
        "AdminRoles": ["jellyfin-admin"], "Roles": ["jellyfin-user", "jellyfin-admin"], "EnableFolderRoles": False,
        "EnableLiveTvRoles": False, "EnableLiveTv": False, "EnableLiveTvManagement": False, "LiveTvRoles": [],
        "LiveTvManagementRoles": [], "FolderRoleMapping": [], "RoleClaim": "realm_access.roles", "OidScopes": [],
        "DefaultProvider": "", "NewPath": True, "DefaultUsernameClaim": "preferred_username",
        "DisableHttps": True, "DisablePushedAuthorization": True, "DoNotValidateEndpoints": False,
        "DoNotValidateIssuerName": False, "DoNotLoadProfile": False,
    }
    status, _ = request("POST", f"{JF}/sso/OID/Add/{PROVIDER}", config, token=token)
    check("before: provider added through the original plug-in", status in (200, 204), str(status))

    # An SSO user the original plug-in creates and links.
    status, early, login_page = sso_sign_in("lab-sso-early")
    check("before: SSO sign-in creates lab-sso-early", status == 200 and early["User"]["Name"] == "lab-sso-early", str(status))
    check("before: Keycloak serves the IceSuite sign-in page", themed(login_page))

    status, _ = password_login("lab-sso-early", "")
    note("before (original): empty-password sign-in to SSO-created lab-sso-early", f"HTTP {status}")

    # A local account with no password, adopted by name at its first SSO sign-in.
    status, adopted = request("POST", f"{JF}/Users/New", {"Name": "lab-adopted"}, token=token)  # pii-scan: allow (API route)
    check("before: local account lab-adopted created without a password", status == 200, str(status))
    status, _, _ = sso_sign_in("lab-adopted")
    check("before: SSO sign-in adopts lab-adopted by name", status == 200, str(status))
    status, _ = password_login("lab-adopted", "")
    check("before (original): lab-adopted accepts the EMPTY password (the hole being fixed)", status == 200, str(status))
    note("before: lab-adopted stands for a profile deliberately left without a password (shared or child profile) "
         "that also has an SSO link; docs/UPGRADING.md covers what changes for it", "")

    # A local account with its own password, to be linked later through the self-service page.
    status, linker = request("POST", f"{JF}/Users/New", {"Name": "lab-linker-local", "Password": ENV["LAB_LOCAL_PASSWORD"]}, token=token)  # pii-scan: allow (API route)
    check("before: local account lab-linker-local created", status == 200, str(status))

    save("before.json", {"early": early["User"]["Id"], "adopted": adopted["Id"], "linker": linker["Id"], "results": results})


def after():
    assert wait_for(f"{JF}/System/Info/Public")
    state = load("before.json")
    token = admin_token()
    status, info = request("GET", f"{JF}/System/Info", token=token)
    check("after: server is Jellyfin 12.x", status == 200 and info["Version"].startswith("12."), info.get("Version", ""))
    status, plugins = request("GET", f"{JF}/Plugins", token=token)
    sso = [p for p in plugins if p["Id"].replace("-", "") == "505ce9d1d91642fa86ca673ef241d7df"]
    check("after: fork 6.0.0.0 loaded under the same plug-in ID", sso and sso[0]["Version"] == "6.0.0.0" and sso[0]["Status"] == "Active", json.dumps(sso))

    status, providers = request("GET", f"{JF}/sso/OID/Get", token=token)
    kc = providers.get(PROVIDER, {}) if isinstance(providers, dict) else {}
    check("after: original settings load (provider, options, links)",
          status == 200 and kc.get("OidClientId") == "jellyfin" and kc.get("RoleClaim") == "realm_access.roles"
          and len(kc.get("CanonicalLinks", {})) == 2, f"{status} links={list(kc.get('CanonicalLinks', {}).keys())}")
    status, _ = request("GET", f"{JF}/sso/OID/Get", token=token, header="X-Emby-Authorization")
    check("after: Jellyfin 12 ignores the legacy X-Emby-Authorization header", status == 401, str(status))

    # Existing link survives: the same account comes back.
    status, early, login_page = sso_sign_in("lab-sso-early")
    check("after: lab-sso-early signs in through Keycloak onto the SAME account",
          status == 200 and early["User"]["Id"] == state["early"], f"{status} {early.get('User', {}).get('Id') if isinstance(early, dict) else early}")
    check("after: Keycloak serves the IceSuite sign-in page", themed(login_page))

    # SSO-linked accounts refuse passwords.
    for user in ("lab-sso-early", "lab-adopted"):
        for label, pw in (("empty", ""), ("guessed", "password")):
            status, _ = password_login(user, pw)
            check(f"after: password sign-in to {user} refused ({label} password)", status == 401, str(status))

    # The deliberately password-less profile now signs in through SSO instead (docs/UPGRADING.md).
    status, adopted, _ = sso_sign_in("lab-adopted")
    check("after: lab-adopted still signs in through Keycloak onto its own account",
          status == 200 and adopted["User"]["Id"] == state["adopted"], str(status))

    # A new SSO user is created and sealed.
    status, late, _ = sso_sign_in("lab-sso-late")
    check("after: SSO sign-in creates lab-sso-late", status == 200 and late["User"]["Name"] == "lab-sso-late", str(status))
    status, _ = password_login("lab-sso-late", "")
    check("after: password sign-in to lab-sso-late refused (empty password)", status == 401, str(status))

    # Self-service linking with the current Authorization header (the ported fix).
    status, local = password_login("lab-linker-local", ENV["LAB_LOCAL_PASSWORD"])
    check("after: lab-linker-local signs in with its own password", status == 200, str(status))
    page, _ = keycloak_sign_in(f"{JF}/sso/OID/start/{PROVIDER}?isLinking=true", "lab-linker")
    check("after: linking page sends Authorization, not X-Emby-Authorization",
          "'Authorization'," in page and "X-Emby-Authorization" not in page)
    data = re.search(r"var data = '([^']+)';", page).group(1)
    body = {"deviceId": "lab-gate-0001", "appName": "IceSuite Lab", "appVersion": "1.0", "deviceName": "gate", "data": data}
    url = f"{JF}/sso/OID/Link/{PROVIDER}/{state['linker']}"
    status, _ = request("POST", url, body, token=local["AccessToken"], header="X-Emby-Authorization")
    check("after: link request with only the legacy header is refused by Jellyfin 12", status == 401, str(status))
    status, _ = request("POST", url, body, token=local["AccessToken"])
    check("after: link request with the current Authorization header succeeds", status in (200, 204), str(status))
    status, linked, _ = sso_sign_in("lab-linker")
    check("after: lab-linker signs in through Keycloak onto the linked local account",
          status == 200 and linked["User"]["Id"] == state["linker"], str(status))

    save("after.json", {"results": results})


if __name__ == "__main__":
    {"before": before, "after": after}[sys.argv[1]]()
    failed = [r for r in results if not r["pass"]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    sys.exit(1 if failed else 0)

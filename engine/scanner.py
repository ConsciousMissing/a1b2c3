import ast, os, re
from pathlib import Path

POLYGLOT_RULES = [
    # 1. Secrets & Credentials (All languages, .env, JSON, YAML, XML, Plist, Terraform)
    ("secret-google-client-secret", "CRITICAL", re.compile(r'GOCSPX-[a-zA-Z0-9_-]{20,}|client_secret[\'"]?\s*[:=]\s*[\'"][^\'"\s]{8,}[\'"]'), "Exposed Google OAuth client_secret. Move to backend secret manager/env vars."),
    ("secret-firebase-service-account", "CRITICAL", re.compile(r'"type"\s*:\s*"service_account"'), "Firebase/GCP Service Account private key committed in repo. Remove and rotate key."),
    ("secret-google-api-key", "HIGH", re.compile(r'AIza[0-9A-Za-z_-]{35}'), "Hardcoded Google API key detected. Restrict key or move to server environment."),

    # 2. Frontend & Web GIS (JS, TS, HTML, NextAuth, React, Vue)
    ("web-deprecated-implicit-flow", "HIGH", re.compile(r'response_type\s*[:=]\s*[\'"](token|id_token)[\'"]'), "Deprecated OAuth Implicit Flow exposes tokens in URL history. Migrate to Authorization Code + PKCE."),
    ("web-missing-csrf-state", "MEDIUM", re.compile(r'accounts\.google\.com/o/oauth2/v2/auth(?![^\n\'"]*state=)'), "OAuth URL missing cryptographic 'state' parameter for CSRF protection."),
    ("web-gis-missing-nonce", "MEDIUM", re.compile(r'google\.accounts\.id\.initialize\s*\('), "Google Identity Services initialize() missing 'nonce' against token replay."),
    ("web-localstorage-token", "HIGH", re.compile(r'localStorage\.setItem\s*\(\s*[\'"][^\'"]*(id_token|access_token|google_token)[^\'"]*[\'"]'), "Storing Google OAuth/ID tokens in localStorage exposes them to XSS. Use HttpOnly cookies."),
    ("web-wildcard-postmessage", "HIGH", re.compile(r'\.postMessage\s*\([^,]+,\s*[\'"]\*[\'"]\s*\)'), "Wildcard '*' targetOrigin in postMessage() can leak OAuth tokens to malicious frames."),

    # 3. Backend Token Verification (Python, Node/TS, Go, Java, C#, PHP, Ruby, Rust)
    ("backend-unverified-jwt-decode", "CRITICAL", re.compile(r'verify(_signature)?[\'"]?\s*[:=]\s*(False|false)|jwtDecode\s*\(|jwt_decode\s*\(|ParseUnverified\s*\(|parseClaimsJwt\s*\('), "ID token decoded without signature verification. Use official Google Auth verifyIdToken()."),
    ("backend-missing-aud-check", "HIGH", re.compile(r'verifyIdToken\s*\(|verify_oauth2_token\s*\(|idtoken\.Validate\s*\('), "ID token verification missing 'audience' (CLIENT_ID) check against confused-deputy attacks."),
    ("backend-missing-iss-check", "MEDIUM", re.compile(r'accounts\.google\.com'), "Ensure token 'iss' claim is strictly validated against 'https://google.com'."),
    ("backend-unverified-email-claim", "HIGH", re.compile(r'email_verified[\'"]?\s*[:=]\s*(False|false)'), "Allowing unverified Google email accounts enables account takeover."),

    # 4. Mobile & Cross-Platform (Android Kotlin/Java, iOS Swift, Flutter Dart, React Native)
    ("mobile-custom-url-scheme", "MEDIUM", re.compile(r'com\.googleusercontent\.apps\.[0-9]+-[a-zA-Z0-9_]+:/oauth'), "Legacy custom URL scheme OAuth redirect. Upgrade to Verified App Links / Universal Links."),
    ("mobile-android-webview-oauth", "CRITICAL", re.compile(r'(WebView|loadUrl)\s*\([^\n]*accounts\.google\.com'), "Google OAuth inside embedded WebView is blocked by Google and vulnerable to credential sniffing. Use Custom Tabs / ASWebAuthenticationSession."),
    ("mobile-ios-sfsafari-deprecated", "MEDIUM", re.compile(r'SFSafariViewController[^\n]*[g]oogle'), "Use ASWebAuthenticationSession instead of raw SFSafariViewController for iOS OAuth."),

    # 5. Infrastructure, Redirects & CORS (Configs, YAML, JSON, Nginx, Express, FastAPI, Spring)
    ("config-insecure-http-redirect", "HIGH", re.compile(r'redirect_uri[\'"]?\s*[:=]\s*[\'"]http://(?!localhost|127\.0\.0\.1|10\.0\.2\.2)'), "Non-localhost HTTP redirect_uri detected. Google OAuth requires HTTPS."),
    ("config-open-redirect-callback", "HIGH", re.compile(r'(redirect_uri|callback_url|returnTo)\s*[:=]\s*(req\.query|request\.args|params\[|\$_GET)'), "User-controlled redirect_uri in OAuth callback enables open-redirect token theft."),
]

SKIP_DIRS = {".git", "node_modules", "__pycache__", "venv", ".venv", "dist", "build", ".next", ".gradle"}

def scan_workspace(target_path: str) -> list[dict]:
    findings, target = [], Path(target_path)
    files = [target] if target.is_file() else [
        Path(r) / f
        for r, d, fs in os.walk(target)
        if not d.__setitem__(slice(None), [x for x in d if x not in SKIP_DIRS])
        for f in fs if not f.endswith(".bak")
    ]

    for fp in files:
        try:
            txt = fp.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        lines = txt.splitlines()
        for idx, line in enumerate(lines, 1):
            for rid, sev, rx, msg in POLYGLOT_RULES:
                if rid == "web-gis-missing-nonce" and "nonce" in txt:
                    continue
                if rid == "backend-missing-aud-check" and ("audience" in txt or "CLIENT_ID" in txt or "GOOGLE_CLIENT_ID" in txt):
                    continue
                if rid == "backend-missing-iss-check":
                    continue
                if rx.search(line):
                    findings.append({"path": str(fp), "check_id": rid, "line": idx, "severity": sev, "message": msg})

        if fp.suffix == ".py" and "email_verified" not in txt:
            try:
                for n in ast.walk(ast.parse(txt)):
                    if isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Constant) and n.slice.value == "email":
                        findings.append({"path": str(fp), "check_id": "ast-py-unverified-email", "line": n.lineno, "severity": "HIGH", "message": "AST Flaw: Accessing email claim without checking email_verified."})
            except SyntaxError:
                pass

    return findings

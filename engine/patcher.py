import datetime, json, os, re, subprocess, urllib.request
from pathlib import Path

def offline_deterministic_patch(file_path: str, content: str, findings: list[dict]) -> str:
    patched = content
    rule_ids = {f["check_id"] for f in findings}

    if "secret-google-client-secret" in rule_ids:
        patched = re.sub(r'([\'"])GOCSPX-[a-zA-Z0-9_-]{20,}\1', 'process.env.GOOGLE_CLIENT_SECRET /* AUREN_REDACTED */', patched)
    if "web-deprecated-implicit-flow" in rule_ids:
        patched = re.sub(r'(response_type\s*[:=]\s*[\'"])(token|id_token)([\'"])', r'\1code\3', patched)
    if "web-wildcard-postmessage" in rule_ids:
        patched = re.sub(r'(\.postMessage\s*\([^,]+,\s*)[\'"]\*[\'"](\s*\))', r'\1window.location.origin\2', patched)
    if "config-insecure-http-redirect" in rule_ids:
        patched = re.sub(r'(redirect_uri[\'"]?\s*[:=]\s*[\'"])http://(?!localhost|127\.0\.0\.1|10\.0\.2\.2)', r'\1https://', patched)

    if "backend-unverified-jwt-decode" in rule_ids and file_path.endswith(".py"):
        if "verify_oauth2_token" not in patched:
            patched = "import os\nfrom google.oauth2 import id_token as google_id_token\nfrom google.auth.transport import requests as google_requests\n\n" + patched
        patched = re.sub(
            r'jwt\.decode\(([^,]+),\s*options=\{"verify_signature":\s*False\}\)',
            r"google_id_token.verify_oauth2_token(\1, google_requests.Request(), os.environ['GOOGLE_CLIENT_ID'])",
            patched,
        )

    if "ast-py-unverified-email" in rule_ids and file_path.endswith(".py"):
        patched = re.sub(
            r'^(\s*)([a-zA-Z0-9_]+)\s*=\s*([a-zA-Z0-9_]+)\[[\'"]email[\'"]\]',
            r"\1if not \3.get('email_verified'):\n\1    raise ValueError('Google email not verified')\n\1\2 = \3['email']",
            patched,
            flags=re.MULTILINE,
        )

    return patched

def resolve_llm_provider() -> tuple[str, str, str] | None:
    """Auto-detects any configured AI provider across all major model ecosystems."""
    if os.getenv("LLM_API_URL"):
        return os.getenv("LLM_API_URL"), os.getenv("LLM_API_KEY", "ollama"), os.getenv("LLM_MODEL", "qwen2.5-coder:7b")
    if os.getenv("OPENROUTER_API_KEY"):
        return "https://openrouter.ai" + "/api/v1/chat/completions", os.getenv("OPENROUTER_API_KEY"), os.getenv("LLM_MODEL", "openrouter/auto")
    if os.getenv("GEMINI_API_KEY"):
        return "https://googleapis.com" + "/v1beta/openai/chat/completions", os.getenv("GEMINI_API_KEY"), os.getenv("LLM_MODEL", "gemini-2.5-flash")
    if os.getenv("OPENAI_API_KEY"):
        return "https://openai.com" + "/v1/chat/completions", os.getenv("OPENAI_API_KEY"), os.getenv("LLM_MODEL", "gpt-4o")
    if os.getenv("ANTHROPIC_API_KEY"):
        return "https://anthropic.com" + "/v1/messages", os.getenv("ANTHROPIC_API_KEY"), os.getenv("LLM_MODEL", "claude-sonnet-4-20250514")
    if os.getenv("GROQ_API_KEY"):
        return "https://groq.com" + "/openai/v1/chat/completions", os.getenv("GROQ_API_KEY"), os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    if os.getenv("DEEPSEEK_API_KEY"):
        return "https://deepseek.com" + "/v1/chat/completions", os.getenv("DEEPSEEK_API_KEY"), os.getenv("LLM_MODEL", "deepseek-coder")
    if os.getenv("XAI_API_KEY"):
        return "https://x.ai" + "/v1/chat/completions", os.getenv("XAI_API_KEY"), os.getenv("LLM_MODEL", "grok-3")
    if os.getenv("MISTRAL_API_KEY"):
        return "https://mistral.ai" + "/v1/chat/completions", os.getenv("MISTRAL_API_KEY"), os.getenv("LLM_MODEL", "codestral-latest")
    return None

def call_universal_llm(file_path: str, file_content: str, findings: list[dict]) -> str:
    provider = resolve_llm_provider()
    if not provider:
        return offline_deterministic_patch(file_path, file_content, findings)

    api_url, api_key, model = provider
    issues_summary = "\n".join(f"- Line {f['line']}: [{f['severity']}] ({f['check_id']}) {f['message']}" for f in findings)
    prompt = (
        "You are AUREN, an autonomous polyglot Security & Coding Agent modeled after ConsciousMissing.\n"
        "Fix ALL detected Google Sign-In / OAuth 2.0 / OIDC vulnerabilities in the file below using official SDK best practices.\n"
        "Return ONLY the complete raw fixed file without markdown fences or explanations.\n\n"
        f"DIAGNOSTICS:\n{issues_summary}\n\nFILE ({file_path}):\n{file_content}"
    )

    if "anthropic.com" in api_url:
        payload = json.dumps({"model": model, "max_tokens": 4096, "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
        headers = {"Content-Type": "application/json", "x-api-key": api_key, "anthropic-version": "2023-06-01"}
    else:
        payload = json.dumps({"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.1}).encode("utf-8")
        headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}

    req = urllib.request.Request(api_url, data=payload, headers=headers, method="POST")
    try:
        resp_ctx = urllib.request.urlopen(req, timeout=60)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("[AUREN WARN] API key unauthorized (401) — falling back to offline deterministic patcher.")
            return offline_deterministic_patch(file_path, file_content, findings)
        raise
    with resp_ctx as resp:
        body = json.loads(resp.read().decode("utf-8"))
        patched = body["content"][0]["text"].strip() if "anthropic.com" in api_url else body["choices"][0]["message"]["content"].strip()
        if patched.startswith("```"):
            lines = patched.splitlines()
            patched = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
        return patched + "\n"

def isolate_and_commit_git(repo_dir: Path, patched_files: list[str]) -> str:
    branch_name = f"auren/fix-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    subprocess.run(["git", "checkout", "-q", "-b", branch_name], cwd=repo_dir)
    subprocess.run(["git", "add"] + patched_files, cwd=repo_dir)
    subprocess.run(["git", "commit", "-q", "-m", f"fix(security): Auren auto-patched {len(patched_files)} file(s)"], cwd=repo_dir)
    diff = subprocess.run(["git", "show", "--stat", "-p", "HEAD"], cwd=repo_dir, capture_output=True, text=True)
    return f"Branch: {branch_name}\n{diff.stdout}"

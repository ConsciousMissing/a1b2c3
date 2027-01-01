import datetime, json, os, smtplib, subprocess, urllib.request
from email.message import EmailMessage

def send_google_chat_alert(webhook_url: str, title: str, summary: str, findings: list[dict]):
    """Sends a formatted security alert card directly to a Google Workspace / Google Chat Space."""
    lines = "\n".join(f"• [{f['severity']}] {f['path']}:{f['line']} — {f['message']}" for f in findings[:10])
    card = {
        "cardsV2": [{
            "cardId": "auren-security-alert",
            "card": {
                "header": {
                    "title": f"AUREN SECURITY ALERT: {title}",
                    "subtitle": f"Google Identity & OAuth Watchdog • {datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
                },
                "sections": [{
                    "widgets": [
                        {"textParagraph": {"text": f"<b>Status:</b> {summary}"}},
                        {"textParagraph": {"text": f"<pre>{lines}</pre>"}},
                    ]
                }],
            },
        }]
    }
    req = urllib.request.Request(
        webhook_url,
        data=json.dumps(card).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.status

def send_gmail_security_alert(recipient: str, subject: str, body: str):
    """Sends an automated security incident/patch report via Gmail SMTP (requires GMAIL_USER & GMAIL_APP_PASSWORD)."""
    sender = os.getenv("GMAIL_USER")
    app_pw = os.getenv("GMAIL_APP_PASSWORD")
    if not sender or not app_pw:
        return False
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = recipient
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("https://gmail.com", 465, timeout=15) as smtp:
        smtp.login(sender, app_pw)
        smtp.send_message(msg)
    return True

def send_termux_android_alert(title: str, content: str):
    """Triggers a native Android system notification if running inside Termux with termux-api."""
    try:
        subprocess.run(
            ["termux-notification", "--title", title, "--content", content, "--priority", "high"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
    except Exception:
        pass

def dispatch_google_alerts(repo_name: str, findings: list[dict], healed_files: list[str], git_report: str = ""):
    """Broadcasts security alerts across all configured Google & Android channels."""
    if not findings:
        return

    status = f"Detected {len(findings)} flaw(s); auto-healed {len(healed_files)} file(s)." if healed_files else f"Detected {len(findings)} unpatched flaw(s)."
    title = f"{repo_name} ({len(findings)} OAuth/GIS Issue{'s' if len(findings) != 1 else ''})"

    # 1. Native Android / Termux Notification
    send_termux_android_alert(f"AUREN ALERT: {title}", status)

    # 2. Google Chat Space Webhook (Workspace / Google Security Team Channel)
    gchat_url = os.getenv("GOOGLE_CHAT_WEBHOOK")
    if gchat_url:
        try:
            send_google_chat_alert(gchat_url, title, status, findings)
            print("[AUREN NOTIFY] Dispatched alert card to Google Chat Space.")
        except Exception as e:
            print(f"[AUREN WARN] Google Chat webhook failed: {e}")

    # 3. Gmail / Google Security Contact Email Alert
    alert_email = os.getenv("GOOGLE_SECURITY_ALERT_EMAIL")
    if alert_email:
        report_lines = "\n".join(f"- [{f['severity']}] {f['path']}:{f['line']} ({f['check_id']}): {f['message']}" for f in findings)
        body = f"AUREN-AGENT AUTOMATED GOOGLE IDENTITY SECURITY REPORT\nRepository: {repo_name}\nSummary: {status}\n\nFINDINGS:\n{report_lines}\n\nGIT DIFF AUDIT:\n{git_report}"
        try:
            if send_gmail_security_alert(alert_email, f"[AUREN ALERT] {title}", body):
                print(f"[AUREN NOTIFY] Dispatched Gmail security report to {alert_email}.")
        except Exception as e:
            print(f"[AUREN WARN] Gmail alert failed: {e}")

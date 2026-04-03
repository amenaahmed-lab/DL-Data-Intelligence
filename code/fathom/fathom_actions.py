"""
Fathom Actions Extractor
Searches Gmail for Fathom meeting emails and extracts actionable items.
Parses both Premium (structured) and Free (chronological) Fathom formats.
Usage:
    python fathom_actions.py --daily     # Last 24 hours
    python fathom_actions.py --weekly    # Last 7 days
"""

import argparse
import base64
import html as html_lib
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]
SETTINGS_DIR = Path(__file__).resolve().parent.parent.parent / "settings" / "google"
RESULTS_DIR = Path(__file__).resolve().parent.parent.parent / "results"
OAUTH_CREDS = SETTINGS_DIR / "oauth-credentials.json"
GMAIL_TOKEN = SETTINGS_DIR / "gmail-token.json"

# The user's name variations for identifying their own actions
USER_NAMES = ["amena", "amena ahmed"]


def get_gmail_service():
    creds = None
    if GMAIL_TOKEN.exists():
        creds = Credentials.from_authorized_user_file(str(GMAIL_TOKEN), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not OAUTH_CREDS.exists():
                print(f"ERROR: OAuth credentials not found at {OAUTH_CREDS}")
                sys.exit(1)
            flow = InstalledAppFlow.from_client_secrets_file(str(OAUTH_CREDS), SCOPES)
            creds = flow.run_local_server(port=0)
        with open(GMAIL_TOKEN, "w") as f:
            f.write(creds.to_json())
    return build("gmail", "v1", credentials=creds)


def search_fathom_emails(service, days_back):
    after_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y/%m/%d")
    query = f"from:fathom.video after:{after_date}"
    results = service.users().messages().list(userId="me", q=query).execute()
    messages = results.get("messages", [])

    emails = []
    for msg in messages:
        full = service.users().messages().get(userId="me", id=msg["id"], format="full").execute()
        headers = {h["name"]: h["value"] for h in full["payload"]["headers"]}
        body = extract_body(full["payload"])
        emails.append({
            "subject": headers.get("Subject", "(no subject)"),
            "date": headers.get("Date", ""),
            "body": body,
        })
    return emails


def clean_html(raw_html):
    text = re.sub(r"<style[^>]*>.*?</style>", "", raw_html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"</p>|</div>|</li>|</tr>|</h[1-6]>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<li[^>]*>", "- ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = html_lib.unescape(text)
    lines = text.split("\n")
    clean_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if re.match(r"^[-a-z]+-[a-z-]+\s*:\s*#?[\w]+;?$", line):
            continue
        if "webkit-" in line or "mso-" in line:
            continue
        if re.match(r"^[a-z-]+:\s*\d+(\.\d+)?(px|em|rem|pt|%);?$", line):
            continue
        clean_lines.append(line)
    return "\n".join(clean_lines)


def extract_body(payload):
    parts = payload.get("parts", [])
    for part in parts:
        if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
            return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
    if payload.get("body", {}).get("data"):
        raw = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")
        return clean_html(raw)
    for part in parts:
        if part.get("mimeType") == "text/html" and part.get("body", {}).get("data"):
            raw = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
            return clean_html(raw)
    for part in parts:
        nested = extract_body(part)
        if nested:
            return nested
    return ""


# ---------------------------------------------------------------------------
# Smart parsing: understand Fathom's email structure
# ---------------------------------------------------------------------------

def get_meeting_name(subject):
    name = re.sub(r'^Recap (of your meeting with |for "?)', "", subject)
    name = re.sub(r'"?\s*$', "", name)
    return name.strip()


def split_before_duplicate(lines):
    """Fathom duplicates content after 'Meeting Summary'. Keep only the first half."""
    for i, line in enumerate(lines):
        if "Meeting Summary" in line and i > 10:
            return lines[:i]
    for i, line in enumerate(lines):
        if line.strip() == "View Meeting" and i > 5:
            return lines[:i]
    return lines


def is_person_name(text):
    text = text.strip()
    if not text or len(text) > 40:
        return False
    return bool(re.match(r"^[A-Z][a-z]+(\s+[A-Z][a-z]+){0,3}$", text))


def parse_premium_actions(lines):
    """Parse 'Action Items' section from Premium Fathom emails.
    Format: action text on one line, person name on the next."""
    actions = []
    in_section = False
    pending_action = None

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if "Action Items" in line:
            in_section = True
            continue
        if "Meeting Summary" in line or line == "View Meeting":
            break
        if not in_section:
            continue
        if "Upgrade to Premium" in line or "unlock AI" in line:
            return []

        if is_person_name(line) and pending_action:
            actions.append({"action": pending_action, "owner": line.strip()})
            pending_action = None
        else:
            if pending_action:
                actions.append({"action": pending_action, "owner": "Unassigned"})
            pending_action = line

    if pending_action:
        actions.append({"action": pending_action, "owner": "Unassigned"})
    return actions


def parse_next_steps(lines):
    """Parse 'Next Steps' section -- items grouped by person/team name."""
    steps = []
    in_section = False
    current_owner = None

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line in ("Next Steps", "Next steps"):
            in_section = True
            continue
        if in_section and re.match(
            r"^(Meeting with|Action Items|Meeting Summary|View Meeting|or Ask Fathom)", line
        ):
            break
        if not in_section:
            continue

        clean = re.sub(r"^[-*]\s*", "", line)
        if re.match(r"^[A-Z][\w\s]+:$", clean):
            current_owner = clean.rstrip(":")
            continue

        if line.startswith(("-", "*", "+")):
            action = re.sub(r"^[-*+]\s*", "", line).strip()
            if action and len(action) > 5:
                steps.append({"action": action, "owner": current_owner or "Unassigned"})

    return steps


def parse_narrative(lines, meeting_name):
    """Extract commitments and directives from chronological Fathom narratives."""
    result = {
        "your_actions": [],
        "you_directed": [],
        "decisions": [],
        "upcoming": [],
    }

    for line in lines:
        line = line.strip()
        if not line or len(line) < 20:
            continue
        if re.match(r"^(FATHOM|\d+$|View Meeting|Upgrade|Chronological|or Ask Fathom)", line):
            continue
        if re.match(r"^.+@\s*\d+:\d+$", line):
            continue

        lower = line.lower()

        mentions_user = any(n in lower for n in USER_NAMES)

        if not mentions_user:
            # Check if someone raised a concern (you need to address it)
            if any(w in lower for w in ["raised concerns", "raised a concern"]):
                result["you_directed"].append(line)
            # Check for deadlines regardless
            elif any(w in lower for w in [
                "next week on friday", "next friday", "early march",
                "by end of", "deadline", "due date", "mid-sprint"
            ]):
                if line not in result["upcoming"]:
                    result["upcoming"].append(line)
            continue

        # --- Lines that mention Amena ---

        # Things she told others to do / made mandatory
        if any(w in lower for w in [
            "makes it mandatory", "made it mandatory",
            "emphasized the need for teams to",
            "stresses the importance", "stressed the importance",
            "encouraged the teams to",
            "reminds the team",
        ]):
            result["you_directed"].append(line)

        # Upcoming events / deadlines she mentioned
        elif any(w in lower for w in [
            "there will be", "will be a mid-sprint",
            "next week", "next friday",
            "upcoming", "presentations", "will be joining",
        ]):
            result["upcoming"].append(line)

        # Decisions / announcements she made
        elif any(w in lower for w in [
            "announced", "has been hired", "has made changes",
            "approved", "decided", "changes she has made",
        ]):
            result["decisions"].append(line)

        # Things she committed to doing herself
        elif any(w in lower for w in [
            "asked if they could reschedule",
            "indicated that she",
            "said they would pick up",
            "saying they would",
            "wanted to use the check-in",
        ]):
            result["your_actions"].append(line)

        # General context -- Amena explaining / discussing (decisions)
        elif any(w in lower for w in [
            "explains that", "explained that",
            "discussed the", "acknowledged the",
            "noted that",
        ]):
            result["decisions"].append(line)

    return result


def is_user_action(owner):
    return any(name in owner.lower() for name in USER_NAMES)


def analyze_meeting(email):
    """Analyze one Fathom email and return structured results."""
    body = email["body"]
    subject = email["subject"]
    meeting_name = get_meeting_name(subject)
    lines = body.split("\n")
    lines = split_before_duplicate(lines)

    premium_actions = parse_premium_actions(lines)
    next_steps = parse_next_steps(lines)
    narrative = parse_narrative(lines, meeting_name)

    result = {
        "meeting": meeting_name,
        "date": email["date"],
        "your_actions": [],
        "follow_up_with": {},
        "decisions": narrative["decisions"],
        "upcoming": narrative["upcoming"],
    }

    for item in premium_actions:
        if is_user_action(item["owner"]):
            result["your_actions"].append(item["action"])
        else:
            result["follow_up_with"].setdefault(item["owner"], []).append(item["action"])

    for item in next_steps:
        if is_user_action(item["owner"]):
            result["your_actions"].append(item["action"])
        else:
            result["follow_up_with"].setdefault(item["owner"], []).append(item["action"])

    for item in narrative["your_actions"]:
        result["your_actions"].append(item)
    for item in narrative["you_directed"]:
        result["follow_up_with"].setdefault("Teams (from discussion)", []).append(item)

    return result


# ---------------------------------------------------------------------------
# Output
# ---------------------------------------------------------------------------

def format_markdown(meetings, mode):
    today = datetime.now().strftime("%Y-%m-%d")
    period = "Daily" if mode == "daily" else "Weekly"

    lines = [
        f"# Fathom {period} Actions - {today}",
        "",
        f"**Period**: {'Last 24 hours' if mode == 'daily' else 'Last 7 days'}",
        f"**Meetings**: {len(meetings)}",
        "",
    ]

    if not meetings:
        lines.append("*No Fathom emails found for this period.*")
        return "\n".join(lines)

    # Aggregate across all meetings
    all_your_actions = []
    all_follow_ups = {}
    all_decisions = []
    all_upcoming = []

    for m in meetings:
        for action in m["your_actions"]:
            all_your_actions.append((action, m["meeting"]))
        for person, actions in m["follow_up_with"].items():
            for action in actions:
                all_follow_ups.setdefault(person, []).append((action, m["meeting"]))
        for d in m["decisions"]:
            all_decisions.append((d, m["meeting"]))
        for u in m["upcoming"]:
            all_upcoming.append((u, m["meeting"]))

    # --- Your Actions ---
    if all_your_actions:
        lines.append("## Your Actions")
        lines.append("")
        for action, meeting in all_your_actions:
            lines.append(f"- [ ] **{action}**")
            lines.append(f"  - *{meeting}*")
        lines.append("")

    # --- Follow Up With (grouped by person) ---
    if all_follow_ups:
        lines.append("## Follow Up With")
        lines.append("")
        for person, items in all_follow_ups.items():
            lines.append(f"### {person}")
            for action, meeting in items:
                lines.append(f"- [ ] {action}")
                lines.append(f"  - *{meeting}*")
            lines.append("")

    # --- Coming Up ---
    if all_upcoming:
        lines.append("## Coming Up")
        lines.append("")
        for item, meeting in all_upcoming:
            lines.append(f"- {item}")
            lines.append(f"  - *{meeting}*")
        lines.append("")

    # --- Decisions & Context ---
    if all_decisions:
        lines.append("## Decisions & Context")
        lines.append("")
        for item, meeting in all_decisions:
            lines.append(f"- {item}")
            lines.append(f"  - *{meeting}*")
        lines.append("")

    # --- Per-meeting breakdown ---
    lines.append("---")
    lines.append("")
    lines.append("## Meeting Breakdown")
    lines.append("")
    for m in meetings:
        lines.append(f"### {m['meeting']}")
        date_clean = m["date"].split(" (")[0] if " (" in m["date"] else m["date"]
        lines.append(f"*{date_clean}*")
        lines.append("")
        if m["your_actions"]:
            lines.append("**You need to:**")
            for a in m["your_actions"]:
                lines.append(f"- [ ] {a}")
            lines.append("")
        if m["follow_up_with"]:
            lines.append("**Check in with:**")
            for person, actions in m["follow_up_with"].items():
                for a in actions:
                    lines.append(f"- [ ] {person}: {a}")
            lines.append("")
        if not m["your_actions"] and not m["follow_up_with"]:
            lines.append("*No specific action items extracted.*")
            lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extract Fathom action items from Gmail")
    parser.add_argument("--daily", action="store_true", help="Last 24 hours")
    parser.add_argument("--weekly", action="store_true", help="Last 7 days")
    args = parser.parse_args()

    if not args.daily and not args.weekly:
        args.daily = True

    mode = "weekly" if args.weekly else "daily"
    days_back = 7 if args.weekly else 1

    print("Connecting to Gmail...")
    service = get_gmail_service()

    print(f"Searching for Fathom emails ({mode}, last {days_back} day(s))...")
    emails = search_fathom_emails(service, days_back)
    print(f"Found {len(emails)} Fathom email(s).")

    print("Analyzing meetings...")
    meetings = [analyze_meeting(email) for email in emails]
    markdown = format_markdown(meetings, mode)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    suffix = "weekly" if mode == "weekly" else "actions"
    output_path = RESULTS_DIR / f"{today}-{suffix}.md"
    output_path.write_text(markdown, encoding="utf-8")
    print(f"Saved to: {output_path}")

    print()
    try:
        sys.stdout.buffer.write(markdown.encode("utf-8"))
        sys.stdout.buffer.write(b"\n")
    except Exception:
        safe = markdown.encode("ascii", errors="replace").decode("ascii")
        print(safe)


if __name__ == "__main__":
    main()

"""
Demo MCP Server — Terminal Info + SQLite + Gmail

Provides tools for:
  1. Terminal / System info (IP, hostname, OS, disk, uptime, etc.)
  2. SQLite database queries (read/write against demo.db)
  3. Gmail integration (read, search, send via Google API)

Run with:
  uv run server.py          # stdio transport (for Claude Desktop / Claude Code)
  uv run server.py --http   # streamable-http transport (for browser clients)
"""

import json
import logging
import os
import platform
import shutil
import socket
import sqlite3
import subprocess
import sys
import time
from datetime import datetime

import httpx
from mcp.server.fastmcp import FastMCP

# ---------------------------------------------------------------------------
# Server setup
# ---------------------------------------------------------------------------
mcp = FastMCP("Demo MCP Server")

logging.basicConfig(level=logging.INFO, stream=sys.stderr)
logger = logging.getLogger("demo-mcp")

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo.db")

# Gmail OAuth — users fill these in from Google Cloud Console
GMAIL_CREDENTIALS_PATH = os.environ.get(
    "GMAIL_CREDENTIALS_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "gmail_credentials.json"),
)
GMAIL_TOKEN_PATH = os.environ.get(
    "GMAIL_TOKEN_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "gmail_token.json"),
)

# ═══════════════════════════════════════════════════════════════════════════
# SECTION 1 — TERMINAL / SYSTEM TOOLS
# ═══════════════════════════════════════════════════════════════════════════


@mcp.tool()
def get_system_info() -> dict:
    """Get comprehensive system information: OS, hostname, architecture, Python version, CPU count."""
    return {
        "hostname": socket.gethostname(),
        "os": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "architecture": platform.machine(),
        "processor": platform.processor() or "N/A",
        "python_version": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "current_user": os.environ.get("USER", os.environ.get("USERNAME", "unknown")),
        "current_directory": os.getcwd(),
        "timestamp": datetime.now().isoformat(),
    }


@mcp.tool()
def get_ip_addresses() -> dict:
    """Get local and public IP addresses of this machine."""
    result = {"local_ips": {}, "public_ip": None}

    # Local IPs
    try:
        hostname = socket.gethostname()
        local_ips = socket.getaddrinfo(hostname, None, socket.AF_INET)
        result["local_ips"]["hostname"] = hostname
        result["local_ips"]["addresses"] = list({addr[4][0] for addr in local_ips})
    except Exception as e:
        result["local_ips"]["error"] = str(e)

    # Fallback: connect to external to find default route IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        result["local_ips"]["default_route"] = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    # Public IP
    try:
        resp = httpx.get("https://api.ipify.org?format=json", timeout=5)
        result["public_ip"] = resp.json().get("ip")
    except Exception as e:
        result["public_ip_error"] = str(e)

    return result


@mcp.tool()
def get_network_info() -> dict:
    """Get network interfaces, DNS servers, and connectivity status."""
    info: dict = {}

    # DNS resolution test
    try:
        start = time.time()
        socket.getaddrinfo("google.com", 443)
        info["dns_resolution_ms"] = round((time.time() - start) * 1000, 2)
        info["internet_reachable"] = True
    except Exception:
        info["internet_reachable"] = False

    # Open ports check on localhost
    common_ports = {22: "SSH", 80: "HTTP", 443: "HTTPS", 3000: "Dev Server", 5432: "PostgreSQL", 8080: "Alt HTTP"}
    open_ports = []
    for port, name in common_ports.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.3)
            if s.connect_ex(("127.0.0.1", port)) == 0:
                open_ports.append({"port": port, "service": name})
            s.close()
        except Exception:
            pass
    info["localhost_open_ports"] = open_ports

    return info


@mcp.tool()
def get_disk_usage() -> dict:
    """Get disk space usage for the root filesystem."""
    usage = shutil.disk_usage("/")
    return {
        "total_gb": round(usage.total / (1024**3), 2),
        "used_gb": round(usage.used / (1024**3), 2),
        "free_gb": round(usage.free / (1024**3), 2),
        "percent_used": round(usage.used / usage.total * 100, 1),
    }


@mcp.tool()
def run_shell_command(command: str) -> dict:
    """
    Run a shell command and return stdout/stderr.
    Only allows safe, read-only commands (ls, cat, echo, date, whoami, pwd, df, free, uptime, ps, env, which, uname, id, hostname, ifconfig, ip).
    """
    ALLOWED_COMMANDS = {
        "ls", "cat", "echo", "date", "whoami", "pwd",
        "df", "free", "uptime", "ps", "env", "which",
        "uname", "id", "hostname", "ifconfig", "ip",
    }
    base_cmd = command.strip().split()[0] if command.strip() else ""
    if base_cmd not in ALLOWED_COMMANDS:
        return {"error": f"Command '{base_cmd}' not allowed. Allowed: {sorted(ALLOWED_COMMANDS)}"}

    try:
        proc = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=10
        )
        return {
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "returncode": proc.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"error": "Command timed out (10s limit)"}
    except Exception as e:
        return {"error": str(e)}


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 2 — SQLITE TOOLS
# ═══════════════════════════════════════════════════════════════════════════


def _get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@mcp.tool()
def list_tables() -> list[str]:
    """List all tables in the demo SQLite database."""
    conn = _get_db()
    rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
    conn.close()
    return [r["name"] for r in rows]


@mcp.tool()
def describe_table(table_name: str) -> list[dict]:
    """Get column info (name, type, nullable, pk) for a table."""
    conn = _get_db()
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    conn.close()
    return [{"name": r["name"], "type": r["type"], "nullable": not r["notnull"], "primary_key": bool(r["pk"])} for r in rows]


@mcp.tool()
def query_database(sql: str) -> dict:
    """
    Execute a READ-ONLY SQL query (SELECT) against the demo database.
    Returns rows and column names.
    """
    sql_stripped = sql.strip().upper()
    if not sql_stripped.startswith("SELECT") and not sql_stripped.startswith("WITH"):
        return {"error": "Only SELECT / WITH queries are allowed for safety."}
    try:
        conn = _get_db()
        cursor = conn.execute(sql)
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return {"columns": columns, "rows": rows, "row_count": len(rows)}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def insert_record(table_name: str, data: dict) -> dict:
    """
    Insert a record into a table. `data` is a dict of column→value pairs.
    Example: insert_record("employees", {"name": "Jane", "department": "Sales", "role": "Rep", "salary": 70000})
    """
    try:
        conn = _get_db()
        cols = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        conn.execute(f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})", list(data.values()))
        conn.commit()
        last_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
        conn.close()
        return {"success": True, "inserted_id": last_id}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def update_record(table_name: str, record_id: int, data: dict) -> dict:
    """Update a record by its id. `data` is a dict of column→new_value pairs."""
    try:
        conn = _get_db()
        set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
        conn.execute(f"UPDATE {table_name} SET {set_clause} WHERE id = ?", list(data.values()) + [record_id])
        conn.commit()
        changes = conn.total_changes
        conn.close()
        return {"success": True, "rows_affected": changes}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def delete_record(table_name: str, record_id: int) -> dict:
    """Delete a record by its id."""
    try:
        conn = _get_db()
        conn.execute(f"DELETE FROM {table_name} WHERE id = ?", [record_id])
        conn.commit()
        conn.close()
        return {"success": True}
    except Exception as e:
        return {"error": str(e)}


# ═══════════════════════════════════════════════════════════════════════════
# SECTION 3 — GMAIL TOOLS (requires google-auth + google-api-python-client)
# ═══════════════════════════════════════════════════════════════════════════

_gmail_service = None


def _get_gmail_service():
    """Lazy-init Gmail API service using OAuth2 credentials."""
    global _gmail_service
    if _gmail_service is not None:
        return _gmail_service

    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
    except ImportError:
        raise RuntimeError(
            "Gmail tools require: pip install google-auth google-auth-oauthlib google-api-python-client"
        )

    SCOPES = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.send",
        "https://www.googleapis.com/auth/gmail.modify",
    ]

    creds = None
    if os.path.exists(GMAIL_TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(GMAIL_TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(GMAIL_CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"Gmail credentials not found at {GMAIL_CREDENTIALS_PATH}. "
                    "Download OAuth client JSON from Google Cloud Console → APIs & Services → Credentials."
                )
            flow = InstalledAppFlow.from_client_secrets_file(GMAIL_CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(GMAIL_TOKEN_PATH, "w") as f:
            f.write(creds.to_json())

    _gmail_service = build("gmail", "v1", credentials=creds)
    return _gmail_service


@mcp.tool()
def gmail_list_messages(max_results: int = 10, query: str = "") -> dict:
    """
    List recent Gmail messages. Optional `query` uses Gmail search syntax
    (e.g. "from:alice@example.com", "is:unread", "subject:invoice").
    """
    try:
        service = _get_gmail_service()
        results = service.users().messages().list(
            userId="me", maxResults=max_results, q=query
        ).execute()
        messages = results.get("messages", [])

        output = []
        for msg_stub in messages:
            msg = service.users().messages().get(
                userId="me", id=msg_stub["id"], format="metadata",
                metadataHeaders=["From", "To", "Subject", "Date"]
            ).execute()
            headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}
            output.append({
                "id": msg["id"],
                "from": headers.get("From", ""),
                "to": headers.get("To", ""),
                "subject": headers.get("Subject", ""),
                "date": headers.get("Date", ""),
                "snippet": msg.get("snippet", ""),
                "labels": msg.get("labelIds", []),
            })
        return {"messages": output, "count": len(output)}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def gmail_read_message(message_id: str) -> dict:
    """Read the full content of a Gmail message by its ID."""
    import base64

    try:
        service = _get_gmail_service()
        msg = service.users().messages().get(userId="me", id=message_id, format="full").execute()
        headers = {h["name"]: h["value"] for h in msg.get("payload", {}).get("headers", [])}

        # Extract body
        body = ""
        payload = msg.get("payload", {})

        def _extract_body(part):
            if part.get("mimeType") == "text/plain" and part.get("body", {}).get("data"):
                return base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="replace")
            for sub in part.get("parts", []):
                result = _extract_body(sub)
                if result:
                    return result
            return ""

        body = _extract_body(payload)
        if not body and payload.get("body", {}).get("data"):
            body = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="replace")

        return {
            "id": msg["id"],
            "from": headers.get("From", ""),
            "to": headers.get("To", ""),
            "subject": headers.get("Subject", ""),
            "date": headers.get("Date", ""),
            "body": body[:5000],  # truncate very long emails
            "labels": msg.get("labelIds", []),
        }
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def gmail_send_message(to: str, subject: str, body: str) -> dict:
    """
    Send an email via Gmail.
    Args:
        to: recipient email address
        subject: email subject line
        body: plain-text email body
    """
    import base64
    from email.mime.text import MIMEText

    try:
        service = _get_gmail_service()
        message = MIMEText(body)
        message["to"] = to
        message["subject"] = subject
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        sent = service.users().messages().send(userId="me", body={"raw": raw}).execute()
        return {"success": True, "message_id": sent["id"]}
    except Exception as e:
        return {"error": str(e)}


@mcp.tool()
def gmail_search(query: str, max_results: int = 5) -> dict:
    """
    Search Gmail with a query string. Uses Gmail search operators:
      - from:user@example.com
      - subject:meeting
      - is:unread
      - after:2026/01/01
      - has:attachment
    """
    return gmail_list_messages(max_results=max_results, query=query)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    transport = "streamable-http" if "--http" in sys.argv else "stdio"
    logger.info(f"Starting Demo MCP Server with {transport} transport")
    mcp.run(transport=transport)

import os
import json
import requests
from datetime import datetime
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

JSONBIN_API_URL = "https://api.jsonbin.io/v3/b"


def build_log_text(user_name: str, user_id: str, messages: list, emails: dict) -> str:
    """Build the same text format as V1_DRA logs."""

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    log_filename = f"{user_name}_{user_id}_{timestamp}.log"

    lines = []
    lines.append("━" * 60)
    lines.append(f"  ResolveX Conversation Log")
    lines.append(f"  User     : {user_name} ({user_id})")
    lines.append(f"  Date     : {datetime.now().strftime('%d %B %Y, %I:%M %p')}")
    lines.append(f"  Log File : {log_filename}")
    lines.append("━" * 60)
    lines.append("")

    # ── emails section ──
    lines.append("  EMAILS USED")
    lines.append(f"  User Email    : {emails.get('user_email', 'N/A')}")
    lines.append(f"  Driver Email  : {emails.get('driver_email', 'N/A')}")
    lines.append(f"  Officer Email : {emails.get('officer_email', 'N/A')}")
    lines.append(f"  Manager Email : {emails.get('manager_email', 'N/A')}")
    lines.append("")

    step = 1
    for msg in messages:

        # ── user message ──
        if isinstance(msg, HumanMessage):
            content = msg.content
            if "[user_id:" in content:
                content = content.split("]")[-1].strip()
                if "[proof_paths:" in content:
                    content = content.split("[proof_paths:")[0].strip()
            lines.append(f"[{step:02d}] USER INPUT")
            lines.append(f"     {content[:300]}")
            lines.append("")
            step += 1

        # ── agent message ──
        elif isinstance(msg, AIMessage):
            if msg.tool_calls:
                for tc in msg.tool_calls:
                    lines.append(f"[{step:02d}] TOOL CALL → {tc['name']}")
                    args = tc.get("args", {})
                    for k, v in args.items():
                        if k == "ride_details":
                            lines.append(f"     {k}: {{ride_id: {v.get('id', 'N/A')}}}")
                        elif k == "proof_paths":
                            lines.append(f"     {k}: {[os.path.basename(p) for p in v]}")
                        else:
                            val = str(v)[:150]
                            lines.append(f"     {k}: {val}")
                    lines.append("")
                    step += 1
            if msg.content and isinstance(msg.content, str) and msg.content.strip():
                lines.append(f"[{step:02d}] AGENT REPLY")
                lines.append(f"     {msg.content[:300]}")
                lines.append("")
                step += 1

        # ── tool result ──
        elif isinstance(msg, ToolMessage):
            tool_name = msg.name if hasattr(msg, "name") else "unknown"
            content = msg.content
            try:
                parsed = json.loads(content)
                if isinstance(parsed, dict):
                    if parsed.get("end"):
                        lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                        lines.append(f"     end=True | message={parsed.get('message', '')[:150]}")
                    elif "verified" in parsed:
                        lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                        lines.append(f"     verified={parsed.get('verified')} | ride_id={parsed.get('ride', {}).get('id', 'N/A')}")
                    elif "success" in parsed:
                        lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                        lines.append(f"     success={parsed.get('success')} | {parsed.get('message', '')[:100]}")
                    else:
                        lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                        lines.append(f"     {str(parsed)[:200]}")
                elif isinstance(parsed, list):
                    lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                    lines.append(f"     {len(parsed)} chunks retrieved")
                else:
                    lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                    lines.append(f"     {str(content)[:200]}")
            except Exception:
                lines.append(f"[{step:02d}] TOOL RESULT ← {tool_name}")
                lines.append(f"     {str(content)[:200]}")

            lines.append("")
            step += 1

    lines.append("━" * 60)
    lines.append(f"  CONVERSATION ENDED")
    lines.append(f"  Total Steps : {step - 1}")
    lines.append("━" * 60)

    return "\n".join(lines), log_filename


def save_conversation_log(user_name: str, user_id: str, messages: list):
    """Build log and save to JSONBin."""

    import streamlit as st

    # ── get emails from session state ──
    emails = {
        "user_email":    st.session_state.get("user_email", "N/A"),
        "driver_email":  st.session_state.get("driver_email", "N/A"),
        "officer_email": st.session_state.get("officer_email", "N/A"),
        "manager_email": st.session_state.get("manager_email", "N/A"),
    }

    # ── build log text ──
    log_text, log_filename = build_log_text(user_name, user_id, messages, emails)

    # ── jsonbin payload ──
    payload = {
        "log_filename": log_filename,
        "user":         user_name,
        "user_id":      user_id,
        "date":         datetime.now().strftime("%d %B %Y, %I:%M %p"),
        "emails":       emails,
        "log":          log_text
    }

    # ── post to jsonbin ──
    try:
        api_key = os.getenv("JSONBIN_API_KEY")
        response = requests.post(
            JSONBIN_API_URL,
            json=payload,
            headers={
                "X-Master-Key": api_key,
                "Content-Type": "application/json",
                "X-Bin-Name": log_filename
            }
        )
        if response.status_code == 200:
            bin_id = response.json().get("metadata", {}).get("id", "unknown")
            print(f"📝 Log saved to JSONBin: {bin_id}")
        else:
            print(f"⚠️ JSONBin error: {response.status_code} — {response.text}")
    except Exception as e:
        print(f"⚠️ Failed to save log: {str(e)}")


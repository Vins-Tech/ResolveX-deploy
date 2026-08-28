import os
import sys
import re
import json
import streamlit as st
from pathlib import Path
import time

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv
load_dotenv(BASE_DIR / ".env")

from PIL import Image as PILImage

# ── page config ──
st.set_page_config(
    page_title="ResolveX",
    page_icon="🚗",
    layout="centered"
)

# ── session state init ──
if "setup_done" not in st.session_state:
    st.session_state.setup_done = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_proof_paths" not in st.session_state:
    st.session_state.session_proof_paths = []
if "conversation_ended" not in st.session_state:
    st.session_state.conversation_ended = False
if "user_id" not in st.session_state:
    st.session_state.user_id = "user_1"
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "uploaded_filenames" not in st.session_state:
    st.session_state.uploaded_filenames = []
if "groq_api_key" not in st.session_state:
    st.session_state.groq_api_key = ""
if "user_email" not in st.session_state:
    st.session_state.user_email = ""
if "driver_email" not in st.session_state:
    st.session_state.driver_email = ""
if "officer_email" not in st.session_state:
    st.session_state.officer_email = ""
if "manager_email" not in st.session_state:
    st.session_state.manager_email = ""

if "thread_id" not in st.session_state:
    st.session_state.thread_id = st.session_state.user_id


# ── helpers ──
def is_valid_email(email: str) -> bool:
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return bool(re.match(pattern, email))


def is_valid_groq_key(api_key: str) -> bool:
    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": "hi"}],
            max_tokens=1
        )
        return True
    except Exception:
        return False


# ══════════════════════════════════════════
# SETUP PAGE
# ══════════════════════════════════════════
if not st.session_state.setup_done:

    logo_path = BASE_DIR / "assets" / "logo.png"
    if logo_path.exists():
        st.image(str(logo_path), width='stretch')

    st.markdown("<h2 style='text-align: center;'>ResolveX</h2>", unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center; color: gray;'>AI Dispute Resolution Agent for Ride-Hailing Platforms</p>",
        unsafe_allow_html=True
    )
    st.markdown("---")

    st.markdown("### ⚙️ Setup — Enter your details to get started")

    # ── project info ──
    st.markdown("""
    <div style="background: #f8f9fa; border-radius: 8px; padding: 16px; margin-bottom: 16px;">
        <h4 style="margin: 0 0 8px 0;">🤔 What is ResolveX?</h4>
        <p style="color: #555; margin: 0 0 8px 0;">
        ResolveX is an AI-powered dispute resolution agent for ride-hailing platforms.
        It handles passenger complaints end-to-end — from intake to action.
        </p>
        <h4 style="margin: 8px 0;">⚡ What happens when you submit a complaint?</h4>
        <p style="color: #555; margin: 0 0 4px 0;">1. 🔍 Agent verifies your ride from the database</p>
        <p style="color: #555; margin: 0 0 4px 0;">2. 📚 Analyzes complaint against platform policies</p>
        <p style="color: #555; margin: 0 0 4px 0;">3. ⚠️ Warns the driver if found at fault</p>
        <p style="color: #555; margin: 0 0 4px 0;">4. 📞 Schedules a support call</p>
        <p style="color: #555; margin: 0 0 8px 0;">5. 📧 Sends emails to all parties with PDF report</p>
        <h4 style="margin: 8px 0;">📧 Why do we need your emails?</h4>
        <p style="color: #555; margin: 0 0 4px 0;">• <b>Your Email</b> — receive support call confirmation + PDF report</p>
        <p style="color: #555; margin: 0 0 4px 0;">• <b>Driver Email</b> — receive warning notice</p>
        <p style="color: #555; margin: 0 0 4px 0;">• <b>Officer Email</b> — receive complaint assignment + PDF report</p>
        <p style="color: #555; margin: 0 0 4px 0;">• <b>Manager Email</b> — alerted if driver exceeds warning limit</p>
        <p style="color: #718096; font-size: 12px; margin: 8px 0 0 0;">
        💡 You can use the same email for all fields to receive all notifications in one inbox.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")

    with st.form("setup_form"):
        st.markdown("#### 📧 Email Recipients")
        user_email    = st.text_input("Your Email",               placeholder="your@gmail.com")
        driver_email  = st.text_input("Driver Email",             placeholder="driver@gmail.com (can be same as yours)")
        officer_email = st.text_input("Support Officer Email",    placeholder="officer@gmail.com (can be same as yours)")
        manager_email = st.text_input("Manager Email",            placeholder="manager@gmail.com (can be same as yours)")

        st.markdown("#### 🔑 API Keys")
        groq_api_key = st.text_input(
            "Groq API Key",
            placeholder="gsk_...",
            type="password",
            help="Get your free API key at console.groq.com"
        )

        st.markdown("")
        submitted = st.form_submit_button("Start ResolveX 🚗", width='stretch')

    if submitted:
        errors = []

        # ── email validation ──
        for label, email in [
            ("Your Email", user_email),
            ("Driver Email", driver_email),
            ("Support Officer Email", officer_email),
            ("Manager Email", manager_email)
        ]:
            if not email:
                errors.append(f"{label} is required")
            elif not is_valid_email(email):
                errors.append(f"{label} is not a valid email address")

        # ── groq key format check ──
        if not groq_api_key:
            errors.append("Groq API key is required")
        elif not groq_api_key.startswith("gsk_"):
            errors.append("Groq API key should start with 'gsk_'")

        if errors:
            for error in errors:
                st.error(f"❌ {error}")
        else:
            # ── ping groq key ──
            with st.spinner("🔑 Validating Groq API key..."):
                if not is_valid_groq_key(groq_api_key):
                    st.error("❌ Groq API key is invalid or has reached its quota. Please check and try again.")
                else:
                    st.session_state.user_email    = user_email
                    st.session_state.driver_email  = driver_email
                    st.session_state.officer_email = officer_email
                    st.session_state.manager_email = manager_email
                    st.session_state.groq_api_key  = groq_api_key
                    st.session_state.setup_done    = True
                    os.environ["GROQ_API_KEY"]     = groq_api_key
                    os.environ["USER_EMAIL"]       = user_email
                    os.environ["DRIVER_EMAIL"]     = driver_email
                    os.environ["OFFICER_EMAIL"]    = officer_email
                    os.environ["MANAGER_EMAIL"]    = manager_email
                    st.success("✅ Setup complete! Loading ResolveX...")
                    st.rerun()

    st.markdown("---")
    st.markdown("""
    <p style='text-align: center; color: gray; font-size: 13px;'>
    ResolveX is a demo project. Your API key is only used during this session and never stored.
    </p>
    """, unsafe_allow_html=True)
    st.markdown(
        "<p style='text-align: center;'>👨‍💻 Built by Vinay S &nbsp;|&nbsp; 📧 vins.techn@gmail.com</p>",
        unsafe_allow_html=True
    )
    st.stop()

# ══════════════════════════════════════════
# MAIN APP
# ══════════════════════════════════════════

os.environ["GROQ_API_KEY"]  = st.session_state.groq_api_key
os.environ["USER_EMAIL"]    = st.session_state.user_email
os.environ["DRIVER_EMAIL"]  = st.session_state.driver_email
os.environ["OFFICER_EMAIL"] = st.session_state.officer_email
os.environ["MANAGER_EMAIL"] = st.session_state.manager_email

from langchain_core.messages import HumanMessage
from agent.agent import agent
from services.image_processor import process_user_input
from db.queries import get_user_by_id
from logger import save_conversation_log

# ── load users from DB ──
@st.cache_resource
def load_users():
    from db.init_db import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    rows = cursor.execute("SELECT id, name FROM users").fetchall()
    conn.close()
    return {row["id"]: row["name"] for row in rows}

DEMO_USERS = load_users()

# ── load rides per user from DB ──
@st.cache_resource
def load_rides():
    from db.init_db import get_connection
    conn = get_connection()
    cursor = conn.cursor()
    rows = cursor.execute("""
        SELECT r.id, r.user_id, r.pickup_location, r.drop_location,
               r.amount, r.estimated_amount, r.status, r.date,
               r.actual_distance, r.estimated_distance,
               r.actual_duration, r.estimated_duration,
               r.cancellation_reason, r.cancelled_by
        FROM rides r
    """).fetchall()
    conn.close()
    rides = {}
    for row in rows:
        uid = row["user_id"]
        if uid not in rides:
            rides[uid] = []
        rides[uid].append(dict(row))
    return rides

ALL_RIDES = load_rides()

# ── fetch user ──
USER_ID   = st.session_state.user_id
user      = get_user_by_id(USER_ID)
USER_NAME = user["name"].split()[0] if user else "there"

config = {"configurable": {"thread_id": st.session_state.thread_id}}

# ── sidebar ──
with st.sidebar:

    # ── user switcher ──
    st.markdown("### 👤 Demo Login")
    selected_user = st.selectbox(
        "Login as:",
        options=list(DEMO_USERS.keys()),
        format_func=lambda x: DEMO_USERS[x],
        index=list(DEMO_USERS.keys()).index(st.session_state.user_id)
    )
    if selected_user != st.session_state.user_id:
        st.session_state.user_id = selected_user
        st.session_state.thread_id = f"{selected_user}_{int(time.time())}"  # ← add this
        st.session_state.messages = []
        st.session_state.session_proof_paths = []
        st.session_state.conversation_ended = False
        st.session_state.last_result = None
        st.session_state.uploaded_filenames = []
        st.rerun()

    # ── user profile ──
    if user:
        st.markdown("### 📋 User Profile")
        st.markdown(f"- **Name:** {user.get('name', 'N/A')}")
        st.markdown(f"- **Phone:** {user.get('phone', 'N/A')}")
        st.markdown(f"- **Member Since:** {user.get('member_since', 'N/A')}")
        st.markdown(f"- **Total Rides:** {user.get('total_rides', 'N/A')}")

    # ── user rides ──
    st.markdown("### 🚗 Your Rides")
    user_rides = ALL_RIDES.get(USER_ID, [])
    if user_rides:
        for ride in user_rides:
            status_color = {
                "completed": "🟢",
                "cancelled": "🔴",
                "ongoing":   "🟡"
            }.get(ride["status"], "⚪")
            with st.expander(
                f"{status_color} **{ride['id']}** — {ride['pickup_location']} → {ride['drop_location']}"
            ):
                st.markdown(f"- **Date:** {ride['date']}")
                st.markdown(f"- **Status:** {ride['status'].upper()}")
                st.markdown(f"- **Pickup:** {ride['pickup_location']}")
                st.markdown(f"- **Drop:** {ride['drop_location']}")
                st.markdown(f"- **Estimated Amount:** Rs. {ride['estimated_amount']}")
                st.markdown(f"- **Actual Amount:** Rs. {ride['amount']}")
                st.markdown(f"- **Estimated Distance:** {ride.get('estimated_distance', 'N/A')} km")
                st.markdown(f"- **Actual Distance:** {ride.get('actual_distance', 'N/A')} km")
                st.markdown(f"- **Estimated Duration:** {ride.get('estimated_duration', 'N/A')} mins")
                st.markdown(f"- **Actual Duration:** {ride.get('actual_duration', 'N/A')} mins")
                if ride.get("cancellation_reason"):
                    st.markdown(f"- **Cancellation Reason:** {ride['cancellation_reason']}")
                if ride.get("cancelled_by"):
                    st.markdown(f"- **Cancelled By:** {ride['cancelled_by'].upper()}")
    else:
        st.caption("No rides found.")

    st.markdown("---")

    # ── sample complaints ──
    st.markdown("### 💬 Sample Complaints to Try")
    st.markdown("""
- *"Driver overcharged me on ride_300"*
- *"Driver was rude to me"*
- *"Driver cancelled my ride"*
- *"Driver was drunk"*
- *"How do I get a refund?"*
- *"What payment methods are accepted?"*
    """)

    st.markdown("---")

    # ── new conversation ──
    if st.button("🔄 New Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.session_proof_paths = []
        st.session_state.conversation_ended = False
        st.session_state.last_result = None
        st.session_state.uploaded_filenames = []
        st.session_state.thread_id = f"{st.session_state.user_id}_{int(time.time())}"  # ← add this
        st.rerun()

    # ── change setup ──
    if st.button("⚙️ Change Setup", width='stretch'):
        st.session_state.setup_done = False
        st.session_state.messages = []
        st.session_state.session_proof_paths = []
        st.session_state.conversation_ended = False
        st.rerun()

    st.markdown("---")

    # ── how to use ──
    st.markdown("### 📖 How to Use")
    st.markdown("""
1. **Select a demo user** from the dropdown
2. **Check your rides** listed above
3. **Try a sample complaint** from the list
4. **Share your Ride ID** when asked
5. **Attach proof** using 📎 if you have any
6. **ResolveX will:**
   - Verify your ride from database
   - Analyze complaint against policies
   - Warn driver if at fault
   - Schedule a support call
   - Send emails to your inbox with PDF report
    """)

    st.markdown("---")

    # ── about ──
    st.markdown("### ℹ️ About ResolveX")
    st.markdown("""
**ResolveX** is an AI-powered dispute resolution
agent built for ride-hailing platforms.

It automates the entire complaint resolution
pipeline — from complaint intake to action.

**Complaint Types Handled:**
- 🚨 Overcharging / fare disputes
- 🗺️ Route deviation
- ❌ Invalid driver cancellations
- 😠 Rude or unprofessional behavior
- 🚗 Late pickups
- 🚨 Safety issues (drunk driving, assault)

**General Questions (FAQ):**
- 💰 Refund process and timelines
- 💳 Accepted payment methods
- 📅 How to cancel a booking
- 🔍 Ride history and receipts
- ⭐ Driver rating system
- 📞 How to contact support

**Key Features:**
- 🤖 Conversational AI agent (LangGraph + GPT-OSS 120B)
- 🔍 Ride verification from database
- 📚 Policy-based complaint analysis (RAG)
- 🖼️ Proof image analysis (Groq Qwen Vision)
- ⚠️ Automated driver warning system
- 📞 Smart call scheduling
- 📧 Email notifications with PDF reports

**Tech Stack:**
- LangChain + LangGraph
- Groq (openai/gpt-oss-120b)
- ChromaDB (RAG)
- SQLite
- Streamlit
- ReportLab (PDF)
    """)

    st.markdown("---")
    st.markdown("👨‍💻 **Built by:** Vinay S")
    st.markdown("📧 [vins.techn@gmail.com](mailto:vins.techn@gmail.com)")

# ── header ──
logo_path = BASE_DIR / "assets" / "logo.png"
if logo_path.exists():
    st.image(str(logo_path), width='stretch')

st.markdown("<h2 style='text-align: center;'>ResolveX</h2>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align: center; color: gray;'>AI Dispute Resolution Agent for Ride-Hailing Platforms</p>",
    unsafe_allow_html=True
)
st.markdown("---")

# ── welcome message ──
if len(st.session_state.messages) == 0:
    welcome = f"""
👋 **Hello {USER_NAME}! I'm ResolveX, your AI dispute resolution agent.**

I can help you with:
- 🚨 Overcharging complaints
- 🗺️ Route deviation issues
- ❌ Driver cancellations
- 😠 Rude driver behavior
- ❓ General questions about refunds, payments, bookings

Check your **rides in the sidebar** and try a **sample complaint**!
    """
    st.session_state.messages.append({
        "role": "assistant",
        "content": welcome
    })

# ── chat history ──
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("proof_paths"):
            for path in message["proof_paths"]:
                if os.path.isfile(path):
                    st.image(path, width=150, caption=os.path.basename(path))

# ── conversation ended ──
if st.session_state.conversation_ended:
    st.success("✅ Complaint resolved! Click 'New Conversation' to start again.")
    st.stop()

# ── proof upload expander ──
with st.expander("📎 Attach proof image (optional)", expanded=False):
    uploaded_file = st.file_uploader(
        "Upload",
        type=["jpg", "jpeg", "png", "webp"],
        key="proof_uploader",
        label_visibility="collapsed"
    )
    if uploaded_file and uploaded_file.name not in st.session_state.uploaded_filenames:
        upload_dir = BASE_DIR / "uploads"
        upload_dir.mkdir(exist_ok=True)
        save_path = str(upload_dir / uploaded_file.name)
        with open(save_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.session_state.session_proof_paths.append(save_path)
        st.session_state.uploaded_filenames.append(uploaded_file.name)
        st.success(f"✅ {uploaded_file.name} attached!")

    if st.session_state.session_proof_paths:
        st.caption(f"📎 Attached: {', '.join([os.path.basename(p) for p in st.session_state.session_proof_paths])}")

# ── chat input ──
query = st.chat_input("Type your message here...")

# ── handle query ──
if query:
    with st.chat_message("user"):
        st.markdown(query)
        if st.session_state.session_proof_paths:
            for path in st.session_state.session_proof_paths:
                if os.path.isfile(path):
                    st.image(path, width=150, caption=os.path.basename(path))

    st.session_state.messages.append({
        "role": "user",
        "content": query,
        "proof_paths": st.session_state.session_proof_paths.copy()
    })

    with st.spinner("🤔 ResolveX is thinking..."):
        try:
            processed_input = process_user_input(
                message=f"[user_id: {USER_ID}] [user_name: {USER_NAME}] {query}",
                image_paths=st.session_state.session_proof_paths
            )

            if st.session_state.session_proof_paths:
                processed_input += f"\n\n[proof_paths: {st.session_state.session_proof_paths}]"

            result = agent.invoke(
                {"messages": [HumanMessage(content=processed_input)]},
                config=config
            )
            st.session_state.last_result = result

            # ── check end_conversation FIRST ──
            should_end = False
            closing_message = None

            for msg in reversed(result["messages"]):
                if hasattr(msg, "content") and isinstance(msg.content, str):
                    try:
                        content = json.loads(msg.content)
                        if isinstance(content, dict) and content.get("end"):
                            closing_message = content["message"]
                            should_end = True
                            break
                    except (json.JSONDecodeError, TypeError):
                        pass

            if should_end:
                with st.chat_message("assistant"):
                    st.markdown(closing_message)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": closing_message
                })
                st.session_state.conversation_ended = True
                save_conversation_log(USER_NAME, USER_ID, result["messages"])

            else:
                response = result["messages"][-1].content
                with st.chat_message("assistant"):
                    st.markdown(response)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response
                })

        except Exception as e:
            import traceback
            print(f"❌ ERROR: {e}")
            traceback.print_exc()

            error_msg = "⚠️ Something went wrong. Please try again."

            if "429" in str(e) or "rate_limit_exceeded" in str(e):
                error_msg = """⚠️ **Your Groq API key has reached its daily token limit.**

To continue using ResolveX:
1. Wait until tomorrow for the limit to reset (free tier: 100k tokens/day)
2. Or upgrade at [console.groq.com/settings/billing](https://console.groq.com/settings/billing)
3. Or use a different Groq API key via **⚙️ Change Setup**"""

            with st.chat_message("assistant"):
                st.markdown(error_msg)
            st.session_state.messages.append({
                "role": "assistant",
                "content": error_msg
            })

    st.rerun()
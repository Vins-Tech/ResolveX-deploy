# ResolveX — AI Dispute Resolution Agent

ResolveX is an AI-powered dispute resolution agent built for ride-hailing platforms.
It handles passenger complaints end-to-end — from intake to action.

🚀 **Live Demo:** [https://vins-tech-resolvex-dispute-agent.streamlit.app/](https://vins-tech-resolvex-dispute-agent.streamlit.app/)

📂 **Development Version:** [https://github.com/Vins-Tech/ResolveX-public](https://github.com/Vins-Tech/ResolveX-public)

---

## ⚡ What ResolveX Does

When a passenger submits a complaint, ResolveX:

1. 🔍 Verifies the ride from the database
2. 📚 Analyzes the complaint against platform policies (RAG)
3. 🖼️ Analyzes any proof images submitted by the passenger
4. ⚠️ Issues a warning to the driver if found at fault
5. 📞 Schedules a support call with the passenger
6. 📧 Sends emails to all parties with a PDF complaint report
7. 🚨 Alerts the manager if driver exceeds the warning limit

---

## 🔄 Agent Flow
```mermaid
flowchart TD
    A[👤 User Message] --> B[🤖 ResolveX Agent\nLlama 3.3 70B]

    B --> C{Intent?}

    C -->|FAQ Question| D[fetch_faqs\nChromaDB RAG]
    D --> E[💬 Answer User]
    E --> Q

    C -->|Complaint| F[verify_ride\nSQLite DB]
    F --> G{Ride Valid?}

    G -->|❌ Not Found| H[💬 Ask for correct Ride ID]
    H --> Q

    G -->|✅ Verified| I[fetch_policies\nChromaDB RAG]
    I --> J{Proof Attached?}

    J -->|✅ Yes| K[🖼️ Image Analysis\nGroq Llama 4 Scout]
    J -->|❌ No| L[warn_driver\nSQLite + Email to Driver]

    K --> L

    L --> M[schedule_call\nEmail to User + Officer\nPDF Report]

    M --> N{Driver Warnings\n> Limit?}

    N -->|✅ Yes| O[📧 Alert Manager Email]
    N -->|❌ No| P[💬 Inform User of Actions Taken]

    O --> P
    P --> Q{User Done?}

    Q -->|❌ No| B
    Q -->|✅ Yes| R[end_conversation\nSave Log to JSONBin]

    style A fill:#4CAF50,color:#fff
    style B fill:#2196F3,color:#fff
    style C fill:#607D8B,color:#fff
    style D fill:#FF9800,color:#fff
    style F fill:#FF9800,color:#fff
    style I fill:#FF9800,color:#fff
    style K fill:#9C27B0,color:#fff
    style L fill:#F44336,color:#fff
    style M fill:#F44336,color:#fff
    style O fill:#F44336,color:#fff
    style R fill:#FF5722,color:#fff
```

---

## 🚨 Complaint Types Handled

- Overcharging / fare disputes
- Route deviation
- Invalid driver cancellations
- Rude or unprofessional behavior
- Late pickups
- Safety issues (drunk driving, assault)

## ❓ General Questions (FAQ)

- Refund process and timelines
- Accepted payment methods
- How to cancel a booking
- Ride history and receipts
- Driver rating system
- How to contact support

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| AI Agent | LangGraph + LangChain |
| LLM | Groq (Llama 3.3 70B) |
| Vision | Groq (Llama 4 Scout) |
| RAG | ChromaDB + HuggingFace Embeddings |
| Database | SQLite |
| PDF Reports | ReportLab |
| Email | SMTP/TLS |
| Frontend | Streamlit |
| Monitoring | LangSmith |

---

## 🔑 Setup

This is the **deployment version** of ResolveX. To run it locally:

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up secrets
Create a `.env` file:
```
AGENT_EMAIL=your_agent_email@gmail.com
AGENT_EMAIL_PWD=your_gmail_app_password
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_PROJECT=ResolveX
JSONBIN_API_KEY=your_jsonbin_key
HF_TOKEN=your_huggingface_token
```

### 4. Run the app
```bash
streamlit run app.py
```

---

## ⚙️ How It Works

The user provides:
- Their email + driver/officer/manager emails
- Their Groq API key (used for LLM + vision, never stored)

ResolveX then handles the entire complaint pipeline automatically.

---

## 📂 Project Structure
```
app_DRA_deploy/
├── app.py                  ← Streamlit frontend
├── agent/
│   ├── agent.py            ← LangGraph agent
│   ├── tools.py            ← Agent tools
│   └── prompt.py           ← System prompt
├── rag/
│   ├── retriever.py        ← ChromaDB retrieval
│   ├── loader.py           ← Knowledge base loader
│   ├── chroma_db/          ← Vector store
│   ├── policies/           ← Policy documents
│   └── faqs/               ← FAQ documents
├── db/
│   ├── init_db.py          ← DB connection
│   └── queries.py          ← DB queries
├── services/
│   ├── email_sender.py     ← Email service
│   ├── email_templates.py  ← Email templates
│   ├── image_processor.py  ← Proof image analysis
│   └── report_generator.py ← PDF report generator
├── assets/logo.png
├── database.db             ← Demo database
├── logger.py               ← JSONBin logging
└── requirements.txt
```

---

## 🔗 Related

- 📂 **Development Version (V1):** [https://github.com/Vins-Tech/ResolveX-public](https://github.com/Vins-Tech/ResolveX-public)
- 🚀 **Live Demo:** `[https://vins-tech-resolvex-dispute-agent.streamlit.app/](https://vins-tech-resolvex-dispute-agent.streamlit.app/)

---

👨‍💻 **Built by Vinay S**
📧 vins.techn@gmail.com

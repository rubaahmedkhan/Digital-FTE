# Digital FTE - AI Employee Automation System

A fully automated **Digital Employee** that monitors WhatsApp messages, Gmail emails, and LinkedIn — then processes, drafts replies, posts content, and manages workflows using **Claude Code AI**. Built on Windows with an **Obsidian vault** as the central workspace.

## What It Does

- **WhatsApp Monitoring** — Automatically reads incoming WhatsApp messages via browser automation (Playwright), categorizes them by urgency, and drafts replies
- **Gmail Monitoring** — Watches your inbox for important emails, flags urgent items, and creates action plans with draft responses
- **LinkedIn Auto-Posting** — Publishes approved posts to LinkedIn instantly when you mark them as approved (watchdog-based, no delay)
- **LinkedIn Engagement Tracking** — Monitors notifications for comments, mentions, and connection requests
- **AI-Powered Processing** — Claude Code analyzes every incoming message, applies business rules from the Company Handbook, and generates professional responses
- **Human-in-the-Loop** — Nothing gets sent without your approval. All replies are drafted first, reviewed by you, then sent
- **MCP Email Server** — Model Context Protocol server for sending/drafting Gmail emails directly from Claude

## Architecture

```
                    ┌──────────────────────────┐
                    │      Obsidian Vault       │
                    │   (Central Workspace)     │
                    └─────────┬────────────────┘
                              │
           ┌──────────────────┼──────────────────┐
           │                  │                  │
    ┌──────▼──────┐   ┌──────▼──────┐   ┌──────▼──────┐
    │   Gmail     │   │  WhatsApp   │   │  LinkedIn   │
    │   Watcher   │   │  Watcher    │   │  Watcher    │
    │  (2 min)    │   │  (30 sec)   │   │  (5 min)    │
    └──────┬──────┘   └──────┬──────┘   └──────┬──────┘
           │                  │                  │
           └──────────────────┼──────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   Needs_Action/   │
                    │  (New items land  │
                    │   here)           │
                    └─────────┬─────────┘
                              │
                    ┌─────────▼─────────┐
                    │   Claude Code     │
                    │  Auto-Trigger     │
                    │  (Processes in    │
                    │   batches)        │
                    └─────────┬─────────┘
                              │
                 ┌────────────┼────────────┐
                 │                         │
       ┌─────────▼─────────┐   ┌──────────▼──────────┐
       │     Plans/        │   │  Pending_Approval/   │
       │  (Action plans)   │   │  (Draft replies)     │
       └───────────────────┘   └──────────┬───────────┘
                                          │
                               ┌──────────▼──────────┐
                               │  Human Reviews &    │
                               │  Approves/Rejects   │
                               └──────────┬──────────┘
                                          │
                            ┌─────────────┼─────────────┐
                            │                           │
                  ┌─────────▼──────┐          ┌─────────▼──────┐
                  │   Approved/    │          │   Rejected/    │
                  │  (Ready to     │          │  (Discarded)   │
                  │   send)        │          └────────────────┘
                  └────────────────┘
```

## Folder Structure

```
D:\DigitalEmploy\
├── AI_Employee_Vault/              # Obsidian vault (central workspace)
│   ├── Needs_Action/               # New items to process (input)
│   ├── Plans/                      # AI-generated action plans (output)
│   ├── Pending_Approval/           # Draft replies for human review
│   ├── Approved/                   # Human-approved replies
│   ├── Done/                       # Completed items
│   ├── Rejected/                   # Rejected items
│   ├── Inbox/                      # Raw incoming files
│   ├── LinkedIn_Pending_Posts/     # Posts waiting to be published
│   ├── LinkedIn_Posted/            # Successfully published posts
│   ├── Company_Handbook.md         # Business rules & AI guidelines
│   ├── Dashboard.md                # Status tracking
│   └── Welcome.md                  # Introduction
├── watchers/                       # Python automation scripts
│   ├── gmail_watcher.py            # Gmail inbox monitor
│   ├── whatsapp_watcher.py         # WhatsApp Web monitor
│   ├── linkedin_watcher.py         # LinkedIn poster & engagement monitor
│   ├── linkedin_post_generator.py  # AI-powered post generation (Gemini)
│   ├── filesystem_watcher.py       # File system monitor
│   ├── claude_code_trigger.py      # Auto-triggers Claude for processing
│   ├── approval_orchestrator.py    # Manages approval workflow
│   ├── email_processor.py          # Email processing logic
│   ├── auto_email_responder.py     # Automated email responses
│   ├── needs_action_watcher.py     # Monitors Needs_Action folder
│   ├── base_watcher.py             # Base class for all watchers
│   ├── pyproject.toml              # Python dependencies
│   └── .env.example                # Environment variables template
├── mcp-servers/                    # MCP server implementations
│   └── email-server/               # Gmail MCP server (Node.js)
│       ├── index.js                # Send/draft emails via MCP
│       └── package.json            # Node.js dependencies
├── CLAUDE.md                       # Claude Code project instructions
├── Company_Handbook.md             # Business rules reference
├── start_all_watchers.bat          # Launch all watchers at once
└── README.md                       # This file
```

## Prerequisites

- **Windows 10/11**
- **Python 3.12+** with [uv](https://docs.astral.sh/uv/) package manager
- **Node.js 18+** (for MCP email server)
- **Claude Code CLI** — `npm install -g @anthropic-ai/claude-code`
- **Obsidian** (optional, for viewing the vault)
- **Google Chrome** (for Playwright browser automation)

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/rubaahmedkhan/Digital-FTE.git
cd Digital-FTE
```

### 2. Set Up Python Environment

```bash
cd watchers
python -m venv .venv
.venv\Scripts\activate
uv sync
playwright install chromium
```

### 3. Configure Environment Variables

```bash
copy .env.example .env
```

Edit `watchers\.env` and add your API keys:

| Variable | Source |
|----------|--------|
| `ANTHROPIC_API_KEY` | [Anthropic Console](https://console.anthropic.com/settings/keys) |
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) |
| `GMAIL_CREDENTIALS_PATH` | [Google Cloud Console](https://console.cloud.google.com/) — OAuth 2.0 Client |

### 4. Set Up Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a project and enable the **Gmail API**
3. Create **OAuth 2.0 Client ID** credentials (Desktop app)
4. Download the JSON file and save as `client_secret_*.json` in the project root
5. Run the Gmail watcher once — it will open a browser for OAuth consent
6. `token.json` will be created automatically after authentication

### 5. Set Up MCP Email Server

```bash
cd mcp-servers\email-server
npm install
```

### 6. Install Playwright Browsers

```bash
cd watchers
.venv\Scripts\python.exe -m playwright install chromium
```

## Usage

### Start All Watchers

Double-click `start_all_watchers.bat` or run:

```bash
start_all_watchers.bat
```

This launches all services in separate windows:

| Watcher | Interval | Function |
|---------|----------|----------|
| Gmail Watcher | 2 minutes | Monitors inbox for new emails |
| WhatsApp Watcher | 30 seconds | Monitors WhatsApp Web messages |
| LinkedIn Watcher | 5 minutes + instant | Posts content & tracks engagement |
| Filesystem Watcher | Real-time | Monitors Inbox folder for new files |
| Approval Orchestrator | 60 seconds | Manages the approval workflow |

### First-Time Login

- **WhatsApp:** Scan the QR code in the browser window that opens
- **LinkedIn:** Log in manually in the browser window (you get 2 minutes)
- Sessions are saved automatically — you only need to do this once

### Post to LinkedIn

1. Tell Claude: *"LinkedIn pe post karo [topic] ke baare mein"* — or create a `.md` file manually in `LinkedIn_Pending_Posts/`
2. Review the post
3. Change `status: pending_review` to `status: approved` in the file
4. Post publishes instantly (watchdog-based, no 5-minute wait)

### How Messages Get Processed

1. Watchers detect new WhatsApp/Email/File
2. A `.md` file is created in `Needs_Action/`
3. Claude Code auto-trigger picks it up in batch (30s collection window)
4. Claude reads the Company Handbook, analyzes messages, and creates:
   - **Action Plan** in `Plans/`
   - **Draft Replies** in `Pending_Approval/`
5. You review drafts in Obsidian and move approved ones to `Approved/`

## Priority System

| Level | Triggers | Examples |
|-------|----------|----------|
| **CRITICAL** | Financial keywords, payment deadlines | Invoices, payments >$500, urgent client requests |
| **HIGH** | Flagged keywords, scheduled deliverables | "urgent", "asap", "deadline", pending approvals |
| **MEDIUM** | Routine requests | Standard monitoring, report generation |
| **LOW** | Organizational tasks | Archive maintenance, cleanup |

## Human-in-the-Loop Rules

The AI Employee **never** acts autonomously on sensitive operations:

- All replies are **drafted first** in `Pending_Approval/` — never sent directly
- Payments over **$500** require explicit human approval
- Financial transfers, contract actions, and sensitive communications are always flagged
- The Company Handbook (`Company_Handbook.md`) defines all business rules the AI follows

## Tech Stack

| Component | Technology |
|-----------|------------|
| AI Processing | Claude Code (Anthropic) |
| Post Generation | Gemini 2.5 Flash (Google) |
| Browser Automation | Playwright (Python) |
| File Monitoring | Watchdog |
| Email API | Gmail API (Google) |
| MCP Server | @modelcontextprotocol/sdk (Node.js) |
| Workspace | Obsidian Vault |
| Platform | Windows 10/11 |

## License

This project is for personal/business use. All rights reserved.

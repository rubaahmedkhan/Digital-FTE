# Digital Employee Automation System - Complete Skill

> **Version:** 2.0
> **Platform:** Windows
> **AI Engine:** Claude Code CLI (`claude -p`)
> **Working Directory:** `D:\DigitalEmploy`
> **Vault:** `D:\DigitalEmploy\AI_Employee_Vault`

---

## 1. SYSTEM OVERVIEW

This is a fully automated Digital Employee system that:
1. **Monitors** incoming WhatsApp messages, Gmail emails, LinkedIn notifications, and file drops
2. **Detects** new items automatically using Python watcher scripts
3. **Triggers** Claude Code CLI to process them (no Google/Gemini - only Claude)
4. **Creates** action plans and reply drafts
5. **Waits** for human approval before sending anything
6. **Executes** approved actions via MCP servers (email/WhatsApp sending)

**Core Principle:** Human-in-the-Loop (HITL) - AI drafts, human approves, then system sends.

---

## 2. COMPLETE FOLDER STRUCTURE

```
D:\DigitalEmploy\
├── AI_Employee_Vault/              <-- Obsidian vault (central workspace)
│   ├── Needs_Action/               <-- NEW items land here (watcher output)
│   ├── Plans/                      <-- Claude creates consolidated plans here
│   ├── Pending_Approval/           <-- Claude creates reply drafts here
│   ├── Approved/                   <-- Human moves approved replies here
│   ├── Done/                       <-- Completed/archived items
│   ├── Rejected/                   <-- Human-rejected items
│   ├── Inbox/                      <-- Raw file drops (filesystem watcher monitors this)
│   ├── LinkedIn_Pending_Posts/     <-- LinkedIn posts awaiting approval
│   ├── LinkedIn_Posted/            <-- Published LinkedIn posts archive
│   ├── Company_Handbook.md         <-- ALL business rules (MUST READ FIRST)
│   ├── Dashboard.md                <-- Status tracking dashboard
│   ├── .whatsapp_history.json      <-- WhatsApp processed messages tracker
│   ├── .linkedin_history.json      <-- LinkedIn processed items tracker
│   └── .claude/                    <-- Individual skill files (legacy)
│       ├── process-emails.md
│       ├── process-whatsapp.md
│       ├── create-action-plan.md
│       ├── process-approvals.md
│       ├── manage-linkedin.md
│       ├── update-dashboard.md
│       └── daily-briefing.md
│
├── watchers/                       <-- Python watcher scripts
│   ├── .venv/                      <-- Python virtual environment
│   ├── base_watcher.py             <-- Abstract base class for all watchers
│   ├── claude_code_trigger.py      <-- CORE: Auto-triggers Claude when files arrive
│   ├── gmail_watcher.py            <-- Monitors Gmail for unread important emails
│   ├── whatsapp_watcher.py         <-- Monitors WhatsApp Web via Playwright
│   ├── linkedin_watcher.py         <-- Monitors LinkedIn engagement via Playwright
│   ├── filesystem_watcher.py       <-- Monitors Inbox/ folder for file drops
│   ├── needs_action_watcher.py     <-- Windows toast notifications for new items
│   ├── approval_orchestrator.py    <-- Manages approval workflow (Pending->Approved->Done)
│   ├── .env                        <-- API keys and paths
│   ├── pyproject.toml              <-- Python dependencies
│   ├── token.json                  <-- Gmail OAuth token
│   ├── whatsapp_session/           <-- Persistent WhatsApp browser session
│   └── linkedin_session/           <-- Persistent LinkedIn browser session
│
├── mcp-servers/                    <-- MCP servers for sending messages
│   ├── email-server/
│   │   └── index.js                <-- Gmail send/draft via MCP protocol
│   ├── whatsapp-server/
│   │   └── index.js                <-- WhatsApp send via MCP protocol
│   └── claude-mcp-config-sample.json
│
├── logs/                           <-- All logs and debug files
│   ├── processed_files.json        <-- Tracks which files have been processed
│   ├── trigger_history.log         <-- Claude trigger event log
│   ├── prompt_*.txt                <-- Generated prompts (for debugging)
│   └── claude_output_*.txt         <-- Claude execution output logs
│
├── .claude/
│   └── skills/
│       └── digital-employee-automation.md  <-- THIS FILE
│
├── CLAUDE.md                       <-- Project instructions for Claude Code
├── start_all_watchers_with_claude.bat  <-- Start everything
├── start_claude_code_trigger.bat       <-- Start only Claude trigger
└── client_secret_*.json            <-- Gmail OAuth credentials
```

---

## 3. COMPLETE AUTOMATION FLOW

```
                    INPUTS
                      |
     +----------------+----------------+
     |                |                |
  Gmail API      WhatsApp Web     Inbox/ folder
  (gmail_        (whatsapp_       (filesystem_
   watcher.py)    watcher.py)      watcher.py)
     |                |                |
     v                v                v
     +----------------+----------------+
                      |
              Needs_Action/ folder
           (WHATSAPP_*.md, EMAIL_*.md, etc.)
                      |
                      v
         claude_code_trigger.py
         (polls every 5 seconds)
                      |
                      v
         Batches files (30 second window)
         (max 20 files per batch)
                      |
                      v
         claude -p --dangerously-skip-permissions
         (runs in same terminal, 5 min timeout)
                      |
          +-----------+-----------+
          |                       |
    Plans/ folder          Pending_Approval/ folder
    (PLAN_*.md)            (REPLY_WHATSAPP_*.md)
    (consolidated)         (REPLY_EMAIL_*.md)
                                  |
                                  v
                        Human reviews in Obsidian
                                  |
                     +------------+------------+
                     |                         |
              Approved/ folder          Rejected/ folder
                     |
                     v
          approval_orchestrator.py
          (checks every 60 seconds)
                     |
                     v
           MCP Servers execute
           (email-server, whatsapp-server)
                     |
                     v
               Done/ folder
```

---

## 4. WATCHER SCRIPTS - COMPLETE REFERENCE

### 4.1 base_watcher.py (Abstract Base Class)

**Purpose:** Template for all watchers
**Location:** `D:\DigitalEmploy\watchers\base_watcher.py`

```python
# Key interface:
class BaseWatcher(ABC):
    def __init__(self, vault_path: str, check_interval: int = 60)

    @abstractmethod
    def check_for_updates(self) -> list:
        """Return list of new items to process."""

    @abstractmethod
    def create_action_file(self, item) -> Path:
        """Create markdown file in Needs_Action/ for the item."""

    def run(self):
        """Main loop: check_for_updates() -> create_action_file() -> sleep"""
```

### 4.2 gmail_watcher.py (Gmail Monitor)

**Purpose:** Monitor Gmail for unread important emails
**Location:** `D:\DigitalEmploy\watchers\gmail_watcher.py`
**Check Interval:** Every 120 seconds (2 minutes)
**Query:** `is:unread is:important`
**Auth:** OAuth2 via `client_secret_*.json` + `token.json`
**API Scope:** `gmail.readonly`

**How it works:**
1. Authenticates with Gmail API using OAuth2
2. Queries for unread important emails
3. For each new email, extracts: sender, subject, date, body
4. Creates `EMAIL_YYYYMMDD_HHMMSS_[id].md` in Needs_Action/
5. Tracks processed message IDs to avoid duplicates

**Output file format:**
```markdown
---
type: email
from: [sender]
subject: [subject]
received: [ISO timestamp]
priority: high
status: pending
message_id: [Gmail message ID]
---

## Email Details
**From:** [sender]
**Subject:** [subject]
**Received:** [timestamp]

## Email Content
[body text]

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Create follow-up task
- [ ] Archive after processing
```

**First-time setup:**
- Needs `client_secret_*.json` from Google Cloud Console
- First run opens browser for OAuth consent
- Token saved to `token.json` for subsequent runs

### 4.3 whatsapp_watcher.py (WhatsApp Monitor)

**Purpose:** Monitor WhatsApp Web for messages containing keywords
**Location:** `D:\DigitalEmploy\watchers\whatsapp_watcher.py`
**Check Interval:** Every 30 seconds
**Keywords:** `urgent`, `asap`, `invoice`, `payment`, `help`, `important`, `emergency`
**Browser:** Playwright (Chromium, non-headless)
**Session:** Persistent in `D:\DigitalEmploy\watchers\whatsapp_session\`

**How it works:**
1. Launches Chromium with persistent session (saves WhatsApp login)
2. Opens `https://web.whatsapp.com`
3. Waits for WhatsApp to load (pane-side element)
4. Strategy 1: Checks all unread chats (up to 10)
5. Strategy 2: Checks top 5 recent chats (even if read)
6. In each chat, checks last 5 messages for keyword matches
7. Creates unique message ID: `{chat_name}_{hash(message_text)}`
8. Only processes messages not in history
9. Creates `WHATSAPP_YYYYMMDD_HHMMSS_[sender].md` in Needs_Action/
10. Saves history to `.whatsapp_history.json`

**Output file format:**
```markdown
---
type: whatsapp_message
from: [Chat Name]
received: [ISO timestamp]
priority: high
status: pending
---

## WhatsApp Message from [Chat Name]

**Message:**
[message text]

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Add to calendar if needed
- [ ] Archive after processing

## Response Template
Reply to [Chat Name] on WhatsApp regarding their message.
```

**First-time setup:**
- First run opens WhatsApp Web in browser
- User must scan QR code with phone
- Session saved automatically for future runs

**Message selectors (for DOM scraping):**
- Chat list: `[data-testid="cell-frame-container"]`
- Unread indicator: `span[data-testid="icon-unread"]`
- Message text: `span.selectable-text`, `[data-testid="msg-text"] span`
- Chat name: `[data-testid="conversation-header"] span[title]`
- Message containers: `[data-testid="msg-container"]`

### 4.4 linkedin_watcher.py (LinkedIn Monitor)

**Purpose:** Monitor LinkedIn engagement and handle auto-posting
**Location:** `D:\DigitalEmploy\watchers\linkedin_watcher.py`
**Check Interval:** Every 300 seconds (5 minutes)
**Browser:** Playwright (Chromium, non-headless)
**Session:** Persistent in `D:\DigitalEmploy\watchers\linkedin_session\`

**How it works:**
1. Checks for pending posts in `LinkedIn_Pending_Posts/` with `status: approved`
2. Monitors LinkedIn notifications for engagement (comments, messages, connection requests)
3. Publishes approved posts via browser automation
4. Creates engagement notification files in Needs_Action/
5. Moves published posts to `LinkedIn_Posted/`

**Post publishing flow:**
1. Opens LinkedIn feed
2. Clicks "Start a post"
3. Types content in editor
4. Clicks Post button
5. Moves file to `LinkedIn_Posted/POSTED_YYYYMMDD_HHMMSS_[name].md`

### 4.5 filesystem_watcher.py (Inbox File Monitor)

**Purpose:** Monitor Inbox/ folder for new file drops
**Location:** `D:\DigitalEmploy\watchers\filesystem_watcher.py`
**Detection:** Real-time via watchdog (FileSystemEventHandler)
**Ignores:** Hidden files (`.`), temp files (`~`), markdown files

**How it works:**
1. Uses watchdog Observer to monitor `Inbox/` folder
2. On new file detected, waits 1 second for complete write
3. Copies file to Needs_Action/
4. Creates metadata markdown file alongside it
5. Deletes original from Inbox/
6. Handles duplicate filenames with counter suffix

### 4.6 needs_action_watcher.py (Desktop Notifications)

**Purpose:** Send Windows toast notifications when new items arrive in Needs_Action/
**Location:** `D:\DigitalEmploy\watchers\needs_action_watcher.py`
**Detection:** Real-time via watchdog
**Notifications:** Windows toast (via `windows-toasts`) or console fallback

### 4.7 approval_orchestrator.py (Approval Workflow)

**Purpose:** Manage Human-in-the-Loop approval workflow
**Location:** `D:\DigitalEmploy\watchers\approval_orchestrator.py`
**Check Interval:** Every 60 seconds
**AI Engine:** None (pure workflow management, no AI calls)

**Monitors:**
- `Pending_Approval/` - Items awaiting human review
- `Approved/` - Items human has approved
- `Rejected/` - Items human has rejected

**Workflow:**
1. Checks for expired approval requests (default 24-hour expiry)
2. Moves expired items to `Rejected/` with `EXPIRED_` prefix
3. Processes approved items (executes action via MCP tools)
4. Logs rejected items with `LOGGED_` prefix

---

## 5. CLAUDE CODE TRIGGER - THE CORE ENGINE

**File:** `D:\DigitalEmploy\watchers\claude_code_trigger.py`
**This is the most important script - it connects everything to Claude.**

### 5.1 Configuration

```python
VAULT_PATH = Path('D:\DigitalEmploy\AI_Employee_Vault')
PROJECT_ROOT = Path('D:\DigitalEmploy')
LOGS_DIR = PROJECT_ROOT / 'logs'
NEEDS_ACTION = VAULT_PATH / 'Needs_Action'
PLANS_DIR = VAULT_PATH / 'Plans'
PENDING_APPROVAL = VAULT_PATH / 'Pending_Approval'

BATCH_WINDOW_SECONDS = 30      # Wait 30s to accumulate files before processing
MAX_BATCH_SIZE = 20             # Max files per Claude session
POLL_INTERVAL_SECONDS = 5       # Check Needs_Action every 5 seconds
```

### 5.2 How It Works

1. **Polling:** Scans `Needs_Action/` every 5 seconds for new `.md` or `.txt` files
2. **Filtering:** Ignores hidden files, temp files, and Claude error files
3. **Batching:** When new files found, starts 30-second batch window to accumulate more
4. **Tracking:** Uses `logs/processed_files.json` to avoid reprocessing
5. **Startup:** On startup, processes any existing unprocessed files (doesn't skip them)
6. **Prompt Generation:** Creates detailed prompt with all file paths and processing instructions
7. **Execution:** Runs `claude -p --dangerously-skip-permissions` via subprocess
8. **Logging:** Saves prompt and Claude output to `logs/` for debugging
9. **Error Handling:** Creates `ERROR_*.md` files in Needs_Action/ on failures

### 5.3 Claude Execution Details

```python
# How Claude is called:
result = subprocess.run(
    f'"{claude_cmd}" -p --dangerously-skip-permissions',
    input=prompt,           # Prompt sent via stdin
    capture_output=True,    # Capture stdout/stderr
    text=True,
    shell=True,             # Needed on Windows for .cmd resolution
    cwd=str(PROJECT_ROOT),  # Working directory: D:\DigitalEmploy
    timeout=300,            # 5 minute timeout
    encoding='utf-8',
    errors='replace'
)
```

### 5.4 Generated Prompt Structure

The trigger generates a prompt that tells Claude to:
1. Read `Company_Handbook.md` first
2. Read each file in the batch
3. Create ONE consolidated plan in `Plans/PLAN_YYYYMMDD_HHMMSS.md`
4. Create individual reply files in `Pending_Approval/`

The prompt includes:
- Timestamp and batch summary
- Full file paths for each item
- Complete plan template with YAML frontmatter
- Complete reply template with YAML frontmatter
- Critical rules (language matching, financial flags, HITL, tone, sensitive data)

### 5.5 Processed Files Tracker

**File:** `D:\DigitalEmploy\logs\processed_files.json`

```json
{
  "processed": [
    "WHATSAPP_20260129_222622_Announcements.md",
    "EMAIL_20260130_060624_abc123.md"
  ],
  "last_updated": "2026-01-30T06:07:00.000000"
}
```

Files are marked as processed even if Claude fails (to avoid infinite retry loops).

---

## 6. COMPANY HANDBOOK - BUSINESS RULES

**File:** `D:\DigitalEmploy\AI_Employee_Vault\Company_Handbook.md`

### 6.1 HITL (Human-in-the-Loop) Rules
- **NEVER** execute financial transactions without explicit approval
- **ALWAYS** create approval requests for:
  - Payments over $500
  - Any financial transfers
  - Sensitive client communications
  - Contract-related actions

### 6.2 Communication Guidelines

**Email:**
- Priority keywords: `urgent`, `asap`, `invoice`, `payment`, `deadline`
- Response time: Create action items within 2 hours
- Tone: Professional, courteous, concise
- Never send without drafting for review first

**WhatsApp:**
- Keywords: `pricing`, `quote`, `urgent`, `help`, `invoice`, `payment`
- Always be polite and professional
- Draft responses for approval before sending

**General:**
- Use proper grammar and spelling
- Maintain helpful, professional tone
- Escalate unclear requests to human review
- **LANGUAGE MATCHING:** Urdu message = Urdu reply, English message = English reply

### 6.3 Financial Management
- Flag payments over $500
- Flag recurring charges increasing >10%
- Flag unknown vendors or recipients
- Flag late payment fees
- Daily dashboard updates, weekly revenue/expense breakdown

### 6.4 Priority Levels
1. **CRITICAL** - Client requests, payment deadlines, urgent communications
2. **HIGH** - Scheduled deliverables, pending approvals, flagged keywords
3. **MEDIUM** - Routine monitoring, report generation
4. **LOW** - Organizational tasks, archive maintenance

### 6.5 Security & Privacy
- NEVER share passwords or API keys
- NEVER include full credit card numbers
- Mask sensitive data (last 4 digits only)
- Keep all data local in vault
- No external uploads without permission

### 6.6 Error Handling
1. STOP current process
2. LOG error in `Needs_Action/ERROR_[timestamp].md`
3. NOTIFY by creating high-priority action item
4. WAIT for human intervention

### 6.7 Acceptable Autonomous Actions
- Read emails and categorize them
- Monitor file system for new documents
- Generate reports and summaries
- Create draft responses
- Update Dashboard
- Move processed items to Done/

---

## 7. OUTPUT TEMPLATES

### 7.1 Plan File Template

**Location:** `Plans/PLAN_YYYYMMDD_HHMMSS.md`

```markdown
---
type: action_plan
created: YYYY-MM-DD HH:MM:SS
status: active
items_count: N
source: whatsapp_messages | email_messages | mixed_messages
processed_by: claude_code
---

# Action Plan - [Full Date]

## Overview
[Count] items detected in Needs_Action/. [Brief type summary].

---

## Message 1: "[Subject]" (from: [Sender])

**Source File:** `[filename]`
**Received:** [date/time]
**Priority:** [CRITICAL/HIGH/MEDIUM/LOW]
**Keywords Detected:** [keywords]

### Analysis
[Analysis in the original message's language]

### Handbook Rules Applied
- [Rule category] > [Specific rule]

### Action Plan
- [x] Action 1.1: [Completed action] (AI - Autonomous)
- [ ] Action 1.2: [Pending action] (HUMAN REQUIRED)

### Drafted Response
> "[Response text]"

---

## Summary Table

| # | Source | Sender | Summary | Priority | Financial? | Human Approval? | Status |
|---|--------|--------|---------|----------|------------|-----------------|--------|
| 1 | WhatsApp | [name] | [summary] | HIGH | No | Yes | Drafted |

## Next Steps
1. [First step]
2. [Second step]
```

### 7.2 WhatsApp Reply Template

**Location:** `Pending_Approval/REPLY_WHATSAPP_YYYYMMDD_HHMMSS_[identifier].md`

```markdown
---
type: whatsapp_reply
to: [recipient]
original_message: "[first 50 chars]"
priority: [level]
created: YYYY-MM-DD HH:MM:SS
status: pending_approval
source_file: [original filename]
plan_reference: PLAN_YYYYMMDD_HHMMSS.md
---

## WhatsApp Reply - [Recipient]

### Original Message
**From:** [sender]
**Message:** [full message]
**Received:** [timestamp]

### Response

[Reply text - MATCH the sender's language]

### Action Notes
- [Context, risks, flags]

### Send Instructions
Move this file to /Approved folder after review to send.
```

### 7.3 Email Reply Template

**Location:** `Pending_Approval/REPLY_EMAIL_YYYYMMDD_HHMMSS_[identifier].md`

```markdown
---
type: email_reply
to: [recipient email]
subject: "Re: [original subject]"
original_message: "[first 50 chars]"
priority: [level]
created: YYYY-MM-DD HH:MM:SS
status: pending_approval
source_file: [original filename]
plan_reference: PLAN_YYYYMMDD_HHMMSS.md
---

## Email Reply - [Subject]

### Original Email
**From:** [sender]
**Subject:** [subject]
**Received:** [timestamp]

### Response

[Reply text - professional tone]

### Action Notes
- [Context, risks, flags]

### Send Instructions
Move this file to /Approved folder after review to send.
```

---

## 8. MCP SERVERS

### 8.1 Email MCP Server

**Location:** `D:\DigitalEmploy\mcp-servers\email-server\index.js`
**Protocol:** MCP (Model Context Protocol) over stdio
**Auth:** Gmail OAuth2 (same credentials as gmail_watcher)

**Available Tools:**
| Tool | Description |
|------|-------------|
| `send_email` | Send email via Gmail API (to, subject, body) |
| `draft_email` | Create Gmail draft without sending (to, subject, body) |

**MCP Config (for Claude Code settings):**
```json
{
  "mcpServers": {
    "email": {
      "command": "node",
      "args": ["D:\\DigitalEmploy\\mcp-servers\\email-server\\index.js"],
      "env": {
        "GMAIL_TOKEN_PATH": "D:\\DigitalEmploy\\watchers\\token.json",
        "GMAIL_CREDENTIALS_PATH": "D:\\DigitalEmploy\\client_secret_*.json"
      }
    }
  }
}
```

### 8.2 WhatsApp MCP Server

**Location:** `D:\DigitalEmploy\mcp-servers\whatsapp-server\index.js`
**Protocol:** MCP over stdio
**Auth:** WhatsApp Web session (Puppeteer + LocalAuth)

**Available Tools:**
| Tool | Description |
|------|-------------|
| `send_whatsapp` | Send WhatsApp message (phone_number, message) |
| `whatsapp_status` | Check WhatsApp connection status |

---

## 9. ENVIRONMENT CONFIGURATION

### 9.1 Environment Variables (.env)

**File:** `D:\DigitalEmploy\watchers\.env`

```env
ANTHROPIC_API_KEY=<your-key>          # Claude API key
VAULT_PATH=D:\DigitalEmploy\AI_Employee_Vault
WHATSAPP_SESSION_PATH=D:\DigitalEmploy\watchers\whatsapp_session
LINKEDIN_SESSION_PATH=D:\DigitalEmploy\watchers\linkedin_session
GMAIL_TOKEN_PATH=D:\DigitalEmploy\watchers\token.json
GMAIL_CREDENTIALS_PATH=D:\DigitalEmploy\client_secret_*.json
```

### 9.2 Python Dependencies

**File:** `D:\DigitalEmploy\watchers\pyproject.toml`

```toml
[project]
requires-python = ">=3.12"
dependencies = [
    "google-api-python-client>=2.187.0",   # Gmail API
    "google-auth>=2.47.0",                  # OAuth
    "google-auth-httplib2>=0.3.0",          # HTTP auth
    "google-auth-oauthlib>=1.2.2",          # OAuth flow
    "watchdog>=6.0.0",                      # File system monitoring
    "windows-toasts>=1.0.0",               # Desktop notifications
    "python-dotenv>=1.0.0",                # .env file loading
]
```

**Additional requirements (not in pyproject.toml):**
- `playwright` - For WhatsApp and LinkedIn browser automation
- After installing playwright: `playwright install chromium`

### 9.3 Node.js Dependencies (MCP Servers)

Each MCP server has its own `package.json`:
- `@modelcontextprotocol/sdk` - MCP protocol
- `googleapis` - Gmail API (email server)
- `whatsapp-web.js` + `qrcode-terminal` - WhatsApp (whatsapp server)
- `dotenv` - Environment variables

---

## 10. STARTUP & OPERATIONS

### 10.1 Start Everything

**Batch file:** `D:\DigitalEmploy\start_all_watchers_with_claude.bat`

This starts in separate windows:
1. Gmail Watcher
2. WhatsApp Watcher
3. LinkedIn Watcher
4. Filesystem Watcher
5. Approval Orchestrator
6. Claude Code Auto-Trigger

**Command:**
```bat
D:\DigitalEmploy\start_all_watchers_with_claude.bat
```

### 10.2 Start Only Claude Trigger

**Batch file:** `D:\DigitalEmploy\start_claude_code_trigger.bat`

Use this if watchers are already running separately.

**Command:**
```bat
D:\DigitalEmploy\start_claude_code_trigger.bat
```

### 10.3 Manual Python Start

```bat
cd D:\DigitalEmploy\watchers
.venv\Scripts\python claude_code_trigger.py
```

### 10.4 First-Time Setup Checklist

1. [ ] Create Python venv: `cd watchers && python -m venv .venv`
2. [ ] Install dependencies: `.venv\Scripts\pip install -e .`
3. [ ] Install Playwright: `.venv\Scripts\pip install playwright && .venv\Scripts\playwright install chromium`
4. [ ] Set up Gmail OAuth: Run gmail_watcher.py once, complete browser auth
5. [ ] Set up WhatsApp: Run whatsapp_watcher.py once, scan QR code
6. [ ] Set up LinkedIn: Run linkedin_watcher.py once, log in to LinkedIn
7. [ ] Install Claude Code CLI: `npm install -g @anthropic-ai/claude-code`
8. [ ] Set ANTHROPIC_API_KEY in `.env`
9. [ ] Install MCP server deps: `cd mcp-servers/email-server && npm install`
10. [ ] Test: Drop a test file in Needs_Action/ and verify Claude processes it

---

## 11. PROCESSING RULES FOR CLAUDE

When Claude Code is triggered to process files, it MUST follow these steps:

### Step 1: Read Company Handbook
```
Read: D:\DigitalEmploy\AI_Employee_Vault\Company_Handbook.md
```
This contains all business rules, HITL policies, tone guidelines, financial thresholds.

### Step 2: Read Each File in Needs_Action/
Read every file listed in the prompt. Extract:
- Sender name
- Message content
- Timestamp
- Type (WhatsApp/Email/File/LinkedIn)
- Urgency keywords

### Step 3: Create ONE Consolidated Plan
- Save to: `Plans/PLAN_YYYYMMDD_HHMMSS.md`
- Include YAML frontmatter
- Analyze each message separately
- Apply handbook rules
- Assign priority levels
- Draft responses inside the plan
- Create summary table
- List next steps

### Step 4: Create Individual Reply Files
For EACH message that needs a reply:
- WhatsApp: `Pending_Approval/REPLY_WHATSAPP_YYYYMMDD_HHMMSS_[id].md`
- Email: `Pending_Approval/REPLY_EMAIL_YYYYMMDD_HHMMSS_[id].md`

### Critical Rules
1. **LANGUAGE MATCHING:** Urdu message = Urdu reply, English = English reply
2. **FINANCIAL FLAG:** payment/invoice/money keywords = CRITICAL priority + HUMAN APPROVAL
3. **HITL:** NEVER approve financial transactions, always flag for human
4. **TONE:** Professional but friendly, match sender's formality level
5. **SENSITIVE DATA:** Never include full account numbers, passwords, API keys
6. **UNCLEAR MESSAGES:** Reply with polite clarification request

---

## 12. PERMISSION BOUNDARIES

### AI CAN Do (Autonomous):
- Read any file in the vault
- Read Company_Handbook.md
- Create files in `Plans/`
- Create files in `Pending_Approval/`
- Create error files in `Needs_Action/`
- Update Dashboard.md
- Generate reports and summaries
- Categorize and prioritize items

### AI CANNOT Do (Requires Human):
- Delete files from any folder
- Send emails or WhatsApp messages directly
- Execute financial transactions
- Modify Company_Handbook.md
- Access external systems without MCP server
- Move files to Approved/ (only human does this)
- Bypass HITL for financial/sensitive items

---

## 13. ERROR HANDLING PROTOCOL

When something goes wrong:

1. **STOP** the current process immediately
2. **LOG** the error:
   ```markdown
   Needs_Action/ERROR_YYYYMMDD_HHMMSS_[source].md
   ```
   With frontmatter: `type: error`, `priority: high`, `source: [component]`
3. **NOTIFY** by creating high-priority action item
4. **WAIT** for human intervention on critical errors

Claude trigger also:
- Saves error output to `logs/claude_output_*.txt`
- Creates `ERROR_*_claude_exit_*.md` if Claude exits with non-zero code
- Marks files as processed even on failure (prevents infinite retry)
- Logs all events to `logs/trigger_history.log`

---

## 14. DEBUGGING & TROUBLESHOOTING

### Check Logs
```
D:\DigitalEmploy\logs\trigger_history.log      - Trigger events
D:\DigitalEmploy\logs\processed_files.json     - Which files were processed
D:\DigitalEmploy\logs\prompt_*.txt             - What prompt was sent to Claude
D:\DigitalEmploy\logs\claude_output_*.txt      - What Claude responded
```

### Common Issues

| Issue | Solution |
|-------|----------|
| Claude not found | Install: `npm install -g @anthropic-ai/claude-code` |
| Files not being processed | Check `processed_files.json` - file may already be marked |
| WhatsApp QR expired | Delete `watchers/whatsapp_session/` and re-scan |
| Gmail auth failed | Delete `token.json` and re-authenticate |
| Claude timeout | Check `logs/claude_output_*.txt` for what happened |
| Trigger ignoring files | Restart trigger - it now processes existing unprocessed files |

### Reset Processed Files
To reprocess all files, clear the processed list:
```json
{
  "processed": [],
  "last_updated": null
}
```
Save to `D:\DigitalEmploy\logs\processed_files.json`

---

## 15. SCHEDULED TASKS (Windows Task Scheduler)

**Setup script:** `D:\DigitalEmploy\setup_task_scheduler.bat`

| Task | Schedule | Description |
|------|----------|-------------|
| Morning Briefing | 8:00 AM daily | Generate daily briefing |
| LinkedIn Post | 10:00 AM weekdays | Post approved LinkedIn content |
| Approval Check | Every 30 minutes | Check for expired/approved items |
| Reasoning Loop | Every 2 hours | Process accumulated items |

---

## 16. DASHBOARD

**File:** `D:\DigitalEmploy\AI_Employee_Vault\Dashboard.md`

Tracks:
- System status (which watchers are active)
- Quick stats (pending, needs action, approval counts)
- Recent activity log
- Urgent items
- Today's priorities

Should be updated by Claude after each processing session.

---

## 17. QUICK REFERENCE CARD

### File Naming Conventions

| Type | Pattern | Location |
|------|---------|----------|
| WhatsApp input | `WHATSAPP_YYYYMMDD_HHMMSS_[sender].md` | Needs_Action/ |
| Email input | `EMAIL_YYYYMMDD_HHMMSS_[id].md` | Needs_Action/ |
| LinkedIn input | `LINKEDIN_YYYYMMDD_HHMMSS.md` | Needs_Action/ |
| Error report | `ERROR_YYYYMMDD_HHMMSS_[source].md` | Needs_Action/ |
| Action plan | `PLAN_YYYYMMDD_HHMMSS.md` | Plans/ |
| WhatsApp reply | `REPLY_WHATSAPP_YYYYMMDD_HHMMSS_[id].md` | Pending_Approval/ |
| Email reply | `REPLY_EMAIL_YYYYMMDD_HHMMSS_[id].md` | Pending_Approval/ |
| LinkedIn post | `POST_YYYYMMDD_HHMMSS_[topic].md` | LinkedIn_Pending_Posts/ |

### Watcher Intervals

| Watcher | Interval | Script |
|---------|----------|--------|
| Gmail | 2 minutes | gmail_watcher.py |
| WhatsApp | 30 seconds | whatsapp_watcher.py |
| LinkedIn | 5 minutes | linkedin_watcher.py |
| Filesystem | Real-time | filesystem_watcher.py |
| Claude Trigger | 5 seconds (poll) + 30s (batch) | claude_code_trigger.py |
| Approval Check | 60 seconds | approval_orchestrator.py |
| Notifications | Real-time | needs_action_watcher.py |

### Priority Keywords

| Source | Keywords | Priority |
|--------|----------|----------|
| Email | urgent, asap, invoice, payment, deadline | HIGH/CRITICAL |
| WhatsApp | pricing, quote, urgent, help, invoice, payment | HIGH/CRITICAL |
| Financial | payment, invoice, money, transfer, refund | CRITICAL |

---

## 18. SUMMARY

This system creates a complete digital employee that:
- **Watches** Gmail, WhatsApp, LinkedIn, and file drops 24/7
- **Detects** important messages using keyword matching
- **Queues** them as markdown files in `Needs_Action/`
- **Triggers** Claude Code CLI automatically within 35 seconds
- **Creates** professional action plans and reply drafts
- **Waits** for human approval (HITL)
- **Sends** approved replies via MCP servers
- **Archives** everything in `Done/` for audit trail
- **Logs** all activity for debugging and compliance

**No Google/Gemini AI is used.** Only Claude Code CLI (`claude -p`) processes messages.
All watchers are Python scripts running independently. Claude is called via subprocess when new items arrive.

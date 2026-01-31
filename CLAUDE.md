# AI Employee - Project Context for Claude Code

## Project Overview

This is a **Digital Employee Automation System** that monitors incoming WhatsApp messages, emails, and files, then automatically processes them using Claude Code. The system runs on Windows and uses an Obsidian vault as its central workspace.

**Working Directory:** `D:\DigitalEmploy`
**Vault:** `D:\DigitalEmploy\AI_Employee_Vault`

---

## Folder Structure

```
D:\DigitalEmploy\
├── AI_Employee_Vault/          ← Obsidian vault (main workspace)
│   ├── Needs_Action/           ← NEW items to process (your input)
│   ├── Plans/                  ← Action plans you create (your output)
│   ├── Pending_Approval/       ← Reply drafts you create (your output - human reviews here)
│   ├── Approved/               ← Human-approved replies ready to send
│   ├── Done/                   ← Completed items
│   ├── Rejected/               ← Rejected items
│   ├── Inbox/                  ← Raw incoming files
│   ├── Company_Handbook.md     ← MUST READ - all business rules
│   ├── Dashboard.md            ← Status tracking
│   └── Welcome.md              ← Introduction
├── watchers/                   ← Python watcher scripts
│   ├── claude_code_trigger.py  ← Auto-triggers you when new files arrive
│   ├── gmail_watcher.py        ← Monitors Gmail
│   ├── whatsapp_watcher.py     ← Monitors WhatsApp
│   └── ...
├── logs/                       ← Trigger logs and prompt history
│   ├── processed_files.json    ← Tracks which files have been processed
│   ├── prompt_*.txt            ← Generated prompts (for debugging)
│   └── trigger_history.log     ← Trigger event log
├── mcp-servers/                ← MCP server configs
└── CLAUDE.md                   ← This file
```

---

## Vault Folders Explained

| Folder | Purpose | Who writes here |
|--------|---------|-----------------|
| `Needs_Action/` | New WhatsApp messages, emails, files that need processing | Watchers (automated) |
| `Plans/` | Consolidated action plans for batches of items | You (Claude) |
| `Pending_Approval/` | Reply drafts for human review before sending | You (Claude) |
| `Approved/` | Human-approved replies ready for sending | Human moves files here |
| `Done/` | Completed and archived items | Human / You |
| `Rejected/` | Items that were reviewed and rejected | Human |
| `Inbox/` | Raw file drops before processing | External sources |

---

## Your Processing Rules

When you receive a batch of files to process, follow these steps:

### Step 1: Read Company_Handbook.md
Always read `D:\DigitalEmploy\AI_Employee_Vault\Company_Handbook.md` first. It contains critical HITL rules, financial thresholds, and communication guidelines.

### Step 2: Read each file in Needs_Action/
Read every file listed in your prompt. Understand the content, sender, urgency, and keywords.

### Step 3: Create ONE consolidated Plan
Save to `Plans/PLAN_YYYYMMDD_HHMMSS.md` with:
- YAML frontmatter (type, created, status, items_count, source, processed_by)
- Overview section
- Per-message analysis sections with: source file, priority, keywords, analysis, handbook rules, action items, drafted response
- Summary table
- Next steps

### Step 4: Create individual Reply files
Save each reply to `Pending_Approval/`:
- WhatsApp: `REPLY_WHATSAPP_YYYYMMDD_HHMMSS_[identifier].md`
- Email: `REPLY_EMAIL_YYYYMMDD_HHMMSS_[identifier].md`

Each reply has YAML frontmatter and includes: original message reference, response text, action notes, send instructions.
Human will review and move to `Approved/` when ready to send.

---

## File Naming Conventions

### Input files (Needs_Action/)
- `WHATSAPP_YYYYMMDD_HHMMSS_[sender].md` - WhatsApp messages
- `EMAIL_YYYYMMDD_HHMMSS_[id].md` - Email messages
- `ERROR_YYYYMMDD_HHMMSS_[source].md` - Error reports

### Output files (Plans/)
- `PLAN_YYYYMMDD_HHMMSS.md` - Action plans

### Output files (Approved/)
- `REPLY_WHATSAPP_YYYYMMDD_HHMMSS_[identifier].md` - WhatsApp replies
- `REPLY_EMAIL_YYYYMMDD_HHMMSS_[identifier].md` - Email replies

---

## Company Handbook - Key Rules (Quick Reference)

### HITL (Human-in-the-Loop)
- **NEVER** execute financial transactions without human approval
- **NEVER** send communications without drafting first
- Create approval requests for: payments >$500, financial transfers, sensitive communications, contract actions

### Communication
- **Email keywords to flag:** urgent, asap, invoice, payment, deadline
- **WhatsApp keywords:** pricing, quote, urgent, help, invoice, payment
- **Tone:** Professional, courteous, concise
- **Language:** Match the sender's language (Urdu message = Urdu reply, English = English)

### Financial
- Flag: payments >$500, recurring charges up >10%, unknown vendors, late fees
- Always mark financial items as CRITICAL priority

### Priority Levels
1. **CRITICAL** - Financial, payment deadlines, urgent client requests
2. **HIGH** - Scheduled deliverables, pending approvals, flagged keywords
3. **MEDIUM** - Routine monitoring, standard requests
4. **LOW** - Organizational tasks, archive maintenance

### Error Handling
- STOP current process
- LOG error in `Needs_Action/ERROR_[timestamp].md`
- NOTIFY by creating high-priority action item
- WAIT for human intervention

---

## Permission Boundaries

### You CAN (Autonomous):
- Read any file in the vault
- Read Company_Handbook.md
- Create files in `Plans/`
- Create files in `Pending_Approval/`
- Create files in `Pending_Approval/`
- Create error files in `Needs_Action/`
- Read files in `Needs_Action/`

### You CANNOT (Requires Human):
- Delete files from any folder
- Send emails or WhatsApp messages directly
- Execute financial transactions
- Modify Company_Handbook.md
- Access external systems without MCP server

---

## Templates

### Plan File Template
```markdown
---
type: action_plan
created: YYYY-MM-DD HH:MM:SS
status: active
items_count: N
source: whatsapp_messages | email_messages | mixed_messages
processed_by: claude_code
---

# Action Plan - [Date]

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

### WhatsApp Reply Template
```markdown
---
type: whatsapp_reply
to: [recipient]
original_message: "[first 50 chars]"
priority: [level]
created: YYYY-MM-DD HH:MM:SS
status: approved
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
This response is ready to send. Review and confirm via WhatsApp MCP server or manually.
```

### Email Reply Template
```markdown
---
type: email_reply
to: [recipient email]
subject: "Re: [original subject]"
original_message: "[first 50 chars]"
priority: [level]
created: YYYY-MM-DD HH:MM:SS
status: approved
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
This response is ready to send. Review and confirm via Gmail or manually.
```

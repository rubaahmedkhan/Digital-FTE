"""
Auto-trigger Claude Code when new items arrive in Needs_Action folder.

Flow:
  New file in Needs_Action/ -> detect in 5s -> batch for 30s ->
  run claude -p directly (same terminal) -> Claude reads files,
  creates Plan in Plans/, replies in Pending_Approval/

No new windows. No batch scripts. Claude runs inline via subprocess.
"""

import os
import sys
import json
import time
import shutil
import subprocess
import threading
from pathlib import Path
from datetime import datetime
import logging


# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────
VAULT_PATH = Path(os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault'))
PROJECT_ROOT = Path(r'D:\DigitalEmploy')
LOGS_DIR = PROJECT_ROOT / 'logs'
NEEDS_ACTION = VAULT_PATH / 'Needs_Action'
PLANS_DIR = VAULT_PATH / 'Plans'
PENDING_APPROVAL = VAULT_PATH / 'Pending_Approval'

BATCH_WINDOW_SECONDS = 30
MAX_BATCH_SIZE = 20
POLL_INTERVAL_SECONDS = 5

PROCESSED_LOG = LOGS_DIR / 'processed_files.json'
TRIGGER_LOG = LOGS_DIR / 'trigger_history.log'


# ──────────────────────────────────────────────
# Logging Setup
# ──────────────────────────────────────────────
def setup_logging():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger('ClaudeCodeTrigger')
    logger.setLevel(logging.INFO)
    if logger.handlers:
        return logger
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(console)
    fh = logging.FileHandler(str(TRIGGER_LOG), encoding='utf-8')
    fh.setLevel(logging.INFO)
    fh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    logger.addHandler(fh)
    return logger


logger = setup_logging()


# ──────────────────────────────────────────────
# Processed Files Tracker
# ──────────────────────────────────────────────
class ProcessedFilesTracker:
    def __init__(self, log_path: Path):
        self.log_path = log_path
        self.data = self._load()

    def _load(self):
        if self.log_path.exists():
            try:
                with open(self.log_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"processed": [], "last_updated": None}
        return {"processed": [], "last_updated": None}

    def _save(self):
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self.data["last_updated"] = datetime.now().isoformat()
        with open(self.log_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def is_processed(self, filename):
        return filename in self.data["processed"]

    def mark_processed(self, filenames):
        for fn in filenames:
            if fn not in self.data["processed"]:
                self.data["processed"].append(fn)
        self._save()

    def get_all_processed(self):
        return self.data["processed"]


# ──────────────────────────────────────────────
# Prompt Generator
# ──────────────────────────────────────────────
def generate_prompt(batch_files):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    date_for_filename = datetime.now().strftime('%Y%m%d_%H%M%S')

    whatsapp_files = []
    email_files = []
    other_files = []
    for fp in batch_files:
        n = fp.name.upper()
        if n.startswith('WHATSAPP_'):
            whatsapp_files.append(fp)
        elif n.startswith('EMAIL_'):
            email_files.append(fp)
        else:
            other_files.append(fp)

    file_list_lines = []
    for i, fp in enumerate(batch_files, 1):
        cat = "WhatsApp" if fp.name.upper().startswith('WHATSAPP_') else \
              "Email" if fp.name.upper().startswith('EMAIL_') else "Other"
        file_list_lines.append(f"  {i}. [{cat}] {fp.name}")
        file_list_lines.append(f"     Path: {fp}")
    file_list = "\n".join(file_list_lines)

    parts = []
    if whatsapp_files:
        parts.append(f"{len(whatsapp_files)} WhatsApp message(s)")
    if email_files:
        parts.append(f"{len(email_files)} Email(s)")
    if other_files:
        parts.append(f"{len(other_files)} Other file(s)")
    summary = ", ".join(parts)

    source_type = "whatsapp_messages" if whatsapp_files and not email_files else \
                  "email_messages" if email_files and not whatsapp_files else "mixed_messages"

    prompt = f"""You are the AI Employee for a digital business. You have new items to process.

=== BATCH PROCESSING SESSION ===
Timestamp: {timestamp}
Total items: {len(batch_files)}
Summary: {summary}

=== FILES TO PROCESS ===
{file_list}

=== INSTRUCTIONS ===
Follow these steps exactly:

STEP 1: Read the Company Handbook
- Read file: D:\\DigitalEmploy\\AI_Employee_Vault\\Company_Handbook.md
- This has ALL business rules (HITL, financial flags, tone, etc.)

STEP 2: Read each new file listed above
- Read every file from the list
- Understand content, sender, urgency, context

STEP 3: Create ONE consolidated Action Plan
- Save to: D:\\DigitalEmploy\\AI_Employee_Vault\\Plans\\PLAN_{date_for_filename}.md
- Format:

---
type: action_plan
created: {timestamp}
status: active
items_count: {len(batch_files)}
source: {source_type}
processed_by: claude_code
---

# Action Plan - {datetime.now().strftime('%B %d, %Y')}

## Overview
[How many items, what types, brief summary]

---

## Message N: "[Brief subject]" (from: [sender])

**Source File:** `[filename]`
**Received:** [date/time from file]
**Priority:** [CRITICAL/HIGH/MEDIUM/LOW]
**Keywords Detected:** [flagged keywords]

### Analysis
[Detailed analysis - Urdu message = Urdu analysis]

### Handbook Rules Applied
[Which Company Handbook rules apply]

### Action Plan
- [x] Action N.1: [what AI did] (AI - Autonomous)
- [ ] Action N.2: [what needs human] (HUMAN REQUIRED)

### Drafted Response
> "[response text]"

---

## Summary Table

| # | Source | Sender | Summary | Priority | Financial? | Human Approval? | Status |
|---|--------|--------|---------|----------|------------|-----------------|--------|

## Next Steps
[numbered list]

STEP 4: Create individual reply files in Pending_Approval/
For EACH message, create a separate reply file:

WhatsApp: D:\\DigitalEmploy\\AI_Employee_Vault\\Pending_Approval\\REPLY_WHATSAPP_{date_for_filename}_[short_id].md
Email: D:\\DigitalEmploy\\AI_Employee_Vault\\Pending_Approval\\REPLY_EMAIL_{date_for_filename}_[short_id].md

Reply format:

---
type: whatsapp_reply OR email_reply
to: [recipient name]
original_message: "[first 50 chars]"
priority: [critical/high/medium/low]
created: {timestamp}
status: pending_approval
source_file: [original filename]
plan_reference: PLAN_{date_for_filename}.md
---

## [WhatsApp/Email] Reply - [Recipient/Subject]

### Original Message
**From:** [sender]
**Message:** [full original message or subject]
**Received:** [timestamp]

### Response

[Reply text - MATCH the language of the original message]

### Action Notes
[bullet points about context, risks, flags]

### Send Instructions
Move this file to /Approved folder after review to send.

=== CRITICAL RULES ===
1. LANGUAGE MATCHING: Urdu message = Urdu reply, English = English reply
2. FINANCIAL FLAG: payment/invoice/money -> CRITICAL, HUMAN APPROVAL required
3. HITL: NEVER approve financial transactions, always flag for human
4. TONE: Professional but friendly, match sender's formality
5. SENSITIVE DATA: Never include full account numbers, passwords, API keys
6. Unclear message -> polite reply asking for clarification

After processing, print: PROCESSING COMPLETE - {len(batch_files)} files processed.
"""
    return prompt, date_for_filename


# ──────────────────────────────────────────────
# Run Claude Directly (no new window)
# ──────────────────────────────────────────────
def run_claude_session(batch_files, tracker):
    if not batch_files:
        return

    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    prompt, date_tag = generate_prompt(batch_files)

    # Save prompt for debugging
    prompt_file = LOGS_DIR / f'prompt_{timestamp}.txt'
    prompt_file.write_text(prompt, encoding='utf-8')
    logger.info(f"Prompt saved: {prompt_file}")

    # Find claude executable - Windows needs full path for .cmd files
    claude_cmd = shutil.which('claude')
    if not claude_cmd:
        # Fallback: known npm global path on Windows
        npm_claude = Path(os.environ.get('APPDATA', '')) / 'npm' / 'claude.cmd'
        if npm_claude.exists():
            claude_cmd = str(npm_claude)
        else:
            claude_cmd = 'claude'  # last resort, hope shell=True resolves it

    logger.info(f"Claude executable: {claude_cmd}")

    print("\n" + "=" * 60)
    print(f"  CLAUDE AUTO-PROCESSING - {len(batch_files)} file(s)")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60 + "\n")

    try:
        # Run claude -p directly in THIS terminal
        # shell=True needed on Windows to resolve .cmd files and PATH
        result = subprocess.run(
            f'"{claude_cmd}" -p --dangerously-skip-permissions',
            input=prompt,
            capture_output=True,
            text=True,
            shell=True,
            cwd=str(PROJECT_ROOT),
            timeout=300,  # 5 minute timeout
            encoding='utf-8',
            errors='replace'
        )

        # Show Claude's output
        if result.stdout:
            print(result.stdout)

        if result.stderr:
            logger.warning(f"Claude stderr: {result.stderr[:500]}")

        if result.returncode == 0:
            logger.info(f"Claude finished successfully (exit code 0)")
            # Mark files as processed
            tracker.mark_processed([fp.name for fp in batch_files])
            logger.info(f"Marked {len(batch_files)} files as processed")
        else:
            logger.error(f"Claude exited with code {result.returncode}")
            # Still mark as processed to avoid infinite retry
            tracker.mark_processed([fp.name for fp in batch_files])

            # Save error info
            error_file = NEEDS_ACTION / f'ERROR_{timestamp}_claude_exit_{result.returncode}.md'
            error_file.write_text(f"""---
type: error
created: {datetime.now().isoformat()}
source: claude_code_trigger
priority: high
---

# Error: Claude exited with code {result.returncode}

## stderr
{result.stderr[:2000] if result.stderr else 'None'}

## stdout (last 1000 chars)
{result.stdout[-1000:] if result.stdout else 'None'}

## Files in batch
{chr(10).join(f'- {fp.name}' for fp in batch_files)}
""", encoding='utf-8')

        # Save Claude output to log
        output_log = LOGS_DIR / f'claude_output_{timestamp}.txt'
        output_log.write_text(
            f"STDOUT:\n{result.stdout or '(empty)'}\n\nSTDERR:\n{result.stderr or '(empty)'}",
            encoding='utf-8'
        )

    except subprocess.TimeoutExpired:
        logger.error("Claude timed out after 5 minutes!")
        tracker.mark_processed([fp.name for fp in batch_files])
    except FileNotFoundError:
        logger.error("'claude' command not found! Make sure Claude CLI is installed and in PATH.")
        logger.error("Install: npm install -g @anthropic-ai/claude-code")
    except Exception as e:
        logger.error(f"Error running Claude: {e}")

    print("\n" + "=" * 60)
    print("  PROCESSING COMPLETE")
    print("=" * 60 + "\n")


# ──────────────────────────────────────────────
# Batch Collector
# ──────────────────────────────────────────────
class BatchCollector:
    def __init__(self, tracker):
        self.tracker = tracker
        self.queue = []
        self.queue_lock = threading.Lock()
        self.timer = None
        self.is_processing = False

    def add_file(self, file_path):
        with self.queue_lock:
            if any(f.name == file_path.name for f in self.queue):
                return
            if self.tracker.is_processed(file_path.name):
                return
            self.queue.append(file_path)
            logger.info(f"  -> Queued ({len(self.queue)}): {file_path.name}")
            if self.timer is None or not self.timer.is_alive():
                logger.info(f"  -> Batch window started ({BATCH_WINDOW_SECONDS}s)...")
                self.timer = threading.Timer(BATCH_WINDOW_SECONDS, self._process_batch)
                self.timer.daemon = True
                self.timer.start()

    def _process_batch(self):
        with self.queue_lock:
            if not self.queue:
                return
            if self.is_processing:
                logger.warning("Claude still running, retry in 30s...")
                self.timer = threading.Timer(BATCH_WINDOW_SECONDS, self._process_batch)
                self.timer.daemon = True
                self.timer.start()
                return
            batch = self.queue[:MAX_BATCH_SIZE]
            overflow = self.queue[MAX_BATCH_SIZE:]
            self.queue = overflow
            self.is_processing = True

        logger.info(f"=== BATCH READY: {len(batch)} files ===")

        try:
            run_claude_session(batch, self.tracker)
        finally:
            self.is_processing = False
            if overflow:
                with self.queue_lock:
                    if self.queue:
                        self.timer = threading.Timer(BATCH_WINDOW_SECONDS, self._process_batch)
                        self.timer.daemon = True
                        self.timer.start()


# ──────────────────────────────────────────────
# Main Polling Watcher
# ──────────────────────────────────────────────
class ClaudeCodeAutoTrigger:
    def __init__(self):
        NEEDS_ACTION.mkdir(parents=True, exist_ok=True)
        PLANS_DIR.mkdir(parents=True, exist_ok=True)
        PENDING_APPROVAL.mkdir(parents=True, exist_ok=True)
        LOGS_DIR.mkdir(parents=True, exist_ok=True)

        self.tracker = ProcessedFilesTracker(PROCESSED_LOG)
        self.known_files = set(self.tracker.get_all_processed())
        self.collector = BatchCollector(self.tracker)
        self._record_startup_files()

    def _record_startup_files(self):
        """On startup, queue existing unprocessed files for processing instead of skipping them."""
        existing_unprocessed = []
        for fp in NEEDS_ACTION.iterdir():
            if fp.is_file() and self._is_valid(fp):
                if not self.tracker.is_processed(fp.name):
                    existing_unprocessed.append(fp)
        if existing_unprocessed:
            logger.info(f"Startup: Found {len(existing_unprocessed)} unprocessed files - will process them")
            for fp in existing_unprocessed:
                self.known_files.add(fp.name)
                self.collector.add_file(fp)
        else:
            logger.info("Startup: No unprocessed files found")
        logger.info(f"Total in processed log: {len(self.tracker.get_all_processed())}")

    def _is_valid(self, fp):
        if not fp.is_file():
            return False
        if fp.name.startswith('.') or fp.name.startswith('~'):
            return False
        if fp.suffix.lower() not in ('.md', '.txt'):
            return False
        if fp.name.startswith('ERROR_') and 'claude' in fp.name.lower():
            return False
        return True

    def _scan(self):
        new = []
        try:
            for fp in NEEDS_ACTION.iterdir():
                if self._is_valid(fp) and fp.name not in self.known_files:
                    n = fp.name.upper()
                    tag = '[WhatsApp]' if n.startswith('WHATSAPP_') else \
                          '[Email]' if n.startswith('EMAIL_') else '[File]'
                    logger.info(f"{tag} NEW: {fp.name}")
                    new.append(fp)
                    self.known_files.add(fp.name)
        except Exception as e:
            logger.error(f"Scan error: {e}")
        return new

    def run(self):
        print(f"""
============================================================
   Claude Code Auto-Trigger
============================================================
   Monitoring:    {NEEDS_ACTION}
   Poll:          every {POLL_INTERVAL_SECONDS}s
   Batch window:  {BATCH_WINDOW_SECONDS}s
   Max batch:     {MAX_BATCH_SIZE} files
   Output:        Plans/ and Pending_Approval/
   Mode:          claude -p (runs in THIS terminal)

   Waiting for new messages...
   Press Ctrl+C to stop.
============================================================
""")
        logger.info("Auto-trigger started (Polling Mode)")

        try:
            while True:
                new_files = self._scan()
                for fp in new_files:
                    self.collector.add_file(fp)
                time.sleep(POLL_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            logger.info("Stopped (Ctrl+C)")
            print("\nStopped.")


# ──────────────────────────────────────────────
# Entry Point
# ──────────────────────────────────────────────
def main():
    global VAULT_PATH, NEEDS_ACTION, PLANS_DIR, PENDING_APPROVAL

    vault_override = os.getenv('VAULT_PATH')
    if len(sys.argv) > 1:
        vault_override = sys.argv[1]
    if vault_override:
        VAULT_PATH = Path(vault_override)
        NEEDS_ACTION = VAULT_PATH / 'Needs_Action'
        PLANS_DIR = VAULT_PATH / 'Plans'
        PENDING_APPROVAL = VAULT_PATH / 'Pending_Approval'

    trigger = ClaudeCodeAutoTrigger()
    trigger.run()


if __name__ == '__main__':
    main()

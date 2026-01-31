# AI Employee Watchers

This directory contains the "sensory system" for your AI Employee - lightweight Python scripts that monitor various inputs and create actionable files for Claude Code to process.

## Overview

Watchers run continuously in the background, monitoring for:
- Important Gmail messages
- New files dropped in the Inbox folder
- (Future) WhatsApp messages, bank transactions, etc.

When a watcher detects something that needs attention, it creates a markdown file in the `/Needs_Action` folder of your vault.

## Available Watchers

### 1. Gmail Watcher (`gmail_watcher.py`)

Monitors your Gmail inbox for important/unread emails and creates action items.

**Features:**
- Checks every 2 minutes for new important emails
- Creates detailed markdown files with email content
- Includes sender, subject, timestamp, and suggested actions
- Uses OAuth2 for secure authentication

**Setup:**
1. Ensure you have Gmail API credentials (JSON file)
2. Run the watcher - it will open a browser for OAuth consent
3. Grant permissions (read-only access to Gmail)
4. Token is saved for future runs

**Usage:**
```bash
# From the watchers directory
uv run gmail_watcher.py
```

### 2. File System Watcher (`filesystem_watcher.py`)

Monitors the `/Inbox` folder for new files and creates action items.

**Features:**
- Real-time monitoring using watchdog
- Copies files to `/Needs_Action`
- Creates metadata files with file info and suggested actions
- Automatically removes files from Inbox after processing

**Usage:**
```bash
# From the watchers directory
uv run filesystem_watcher.py
```

### 3. Needs_Action Watcher (`needs_action_watcher.py`)

Monitors the `/Needs_Action` folder and sends desktop notifications when new items arrive.

**Features:**
- Real-time monitoring of the Needs_Action folder
- Windows desktop notifications (toast notifications)
- Distinguishes between emails and files
- Notifies you immediately when action is required

**Usage:**
```bash
# From the watchers directory
uv run needs_action_watcher.py
```

## Installation

```bash
cd watchers
uv sync
```

## Running Watchers

### Quick Start (Recommended)

Run all watchers at once using the batch script from the parent directory:

```bash
cd D:\DigitalEmploy
start_watchers.bat
```

This will launch three separate windows:
1. Gmail Watcher - monitors important emails
2. File System Watcher - monitors Inbox folder
3. Claude Code Notifier - sends notifications for new action items

### Manual Start

```bash
# Gmail watcher
uv run gmail_watcher.py

# File system watcher
uv run filesystem_watcher.py

# Needs_Action watcher (notifications)
uv run needs_action_watcher.py
```

## Testing

To test the notification system, run from the parent directory:

```bash
cd D:\DigitalEmploy
test_notification_system.bat
```

This will create test files in the Needs_Action folder and trigger notifications.

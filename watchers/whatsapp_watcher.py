"""WhatsApp watcher for monitoring important messages."""

import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from base_watcher import BaseWatcher


class WhatsAppWatcher(BaseWatcher):
    """Monitor WhatsApp Web for urgent messages."""

    def __init__(self, vault_path: str, session_path: str):
        """
        Initialize WhatsApp watcher.

        Args:
            vault_path: Path to the Obsidian vault
            session_path: Path to store browser session data
        """
        super().__init__(vault_path, check_interval=30)
        self.session_path = Path(session_path)
        self.keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'important', 'emergency']
        self.processed_messages = set()

        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)

        # Load processed messages history
        self.history_file = self.vault_path / '.whatsapp_history.json'
        self._load_history()

    def _load_history(self):
        """Load previously processed messages."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.processed_messages = set(data.get('processed', []))
            except Exception as e:
                self.logger.warning(f'Could not load history: {e}')

    def _save_history(self):
        """Save processed messages to history file."""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump({'processed': list(self.processed_messages)}, f)
        except Exception as e:
            self.logger.error(f'Could not save history: {e}')

    def _get_chat_list_items(self, page):
        """Get all visible chat list items from the sidebar."""
        selectors = [
            '[data-testid="cell-frame-container"]',
            'div[data-testid="list-item-container"]',
            '#pane-side > div > div > div > div',
        ]
        for selector in selectors:
            items = page.query_selector_all(selector)
            if items:
                self.logger.info(f'Found {len(items)} chats using selector: {selector}')
                return items
        self.logger.warning('Could not find chat list items with any selector')
        return []

    def _get_message_text(self, msg_elem):
        """Try multiple selectors to extract message text."""
        selectors = [
            'span.selectable-text',
            '[data-testid="msg-text"] span',
            'span[dir="ltr"]',
            'span[dir="rtl"]',
            'div.copyable-text span',
        ]
        for selector in selectors:
            text_elem = msg_elem.query_selector(selector)
            if text_elem:
                try:
                    text = text_elem.inner_text()
                    if text and text.strip():
                        return text
                except Exception:
                    continue
        return None

    def check_for_updates(self) -> list:
        """
        Check WhatsApp Web for new important messages.
        Checks both unread chats AND recent chats to catch messages
        that may have been marked as read during sync.

        Returns:
            list: List of dictionaries containing message data
        """
        messages = []

        try:
            with sync_playwright() as p:
                self.logger.info('Launching browser...')

                # Launch persistent context to maintain WhatsApp login
                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://web.whatsapp.com', timeout=60000)

                # Wait for WhatsApp to load
                try:
                    page.wait_for_selector('#pane-side', timeout=90000)
                    self.logger.info('WhatsApp loaded successfully')
                except PlaywrightTimeoutError:
                    self.logger.warning('WhatsApp not loaded - please scan QR code or wait for sync')
                    page.wait_for_timeout(30000)
                    browser.close()
                    return []

                # Wait extra for messages to fully sync
                page.wait_for_timeout(3000)

                # Strategy 1: Check unread chats first
                unread_chats = page.query_selector_all('span[data-testid="icon-unread"]')
                self.logger.info(f'Found {len(unread_chats)} unread chats')

                checked_chat_names = set()

                for i, unread_indicator in enumerate(unread_chats[:10]):
                    try:
                        chat_element = unread_indicator.evaluate_handle(
                            '(el) => el.closest("[data-testid=\'cell-frame-container\']") || el.closest("[data-testid=\'list-item-container\']") || el.closest("div[tabindex]")'
                        )
                        if not chat_element.as_element():
                            continue
                        chat_element.as_element().click()
                        page.wait_for_timeout(1500)

                        chat_name = self._get_chat_name(page)
                        checked_chat_names.add(chat_name)
                        self.logger.info(f'Checking unread chat: {chat_name}')

                        new_msgs = self._extract_messages_from_chat(page, chat_name)
                        messages.extend(new_msgs)

                    except Exception as e:
                        self.logger.error(f'Error processing unread chat {i}: {e}')
                        continue

                # Strategy 2: Also check the top N recent chats (even if read)
                # This catches messages that were already synced/read
                chat_items = self._get_chat_list_items(page)
                recent_limit = min(5, len(chat_items))

                for i in range(recent_limit):
                    try:
                        # Re-query because DOM may have changed after clicking
                        chat_items = self._get_chat_list_items(page)
                        if i >= len(chat_items):
                            break

                        chat_items[i].click()
                        page.wait_for_timeout(1500)

                        chat_name = self._get_chat_name(page)

                        # Skip if already checked via unread strategy
                        if chat_name in checked_chat_names:
                            self.logger.info(f'Skipping already checked chat: {chat_name}')
                            continue

                        checked_chat_names.add(chat_name)
                        self.logger.info(f'Checking recent chat: {chat_name}')

                        new_msgs = self._extract_messages_from_chat(page, chat_name)
                        messages.extend(new_msgs)

                    except Exception as e:
                        self.logger.error(f'Error processing recent chat {i}: {e}')
                        continue

                self.logger.info(f'Total new keyword messages found: {len(messages)}')
                browser.close()

        except Exception as e:
            self.logger.error(f'Error checking WhatsApp: {e}')

        # Save history after checking
        if messages:
            self._save_history()

        return messages

    def _get_chat_name(self, page):
        """Extract the current chat name from conversation header."""
        selectors = [
            '[data-testid="conversation-header"] span[title]',
            'header span[title]',
            '[data-testid="conversation-info-header"] span[title]',
        ]
        for selector in selectors:
            elem = page.query_selector(selector)
            if elem:
                name = elem.get_attribute('title')
                if name:
                    return name
        return 'Unknown'

    def _extract_messages_from_chat(self, page, chat_name):
        """Extract keyword-matching messages from the currently open chat."""
        messages = []

        # Try multiple selectors for message containers
        msg_selectors = [
            '[data-testid="msg-container"]',
            'div.message-in, div.message-out',
            '[class*="message"]',
        ]

        message_elements = []
        for selector in msg_selectors:
            message_elements = page.query_selector_all(selector)
            if message_elements:
                self.logger.info(f'Found {len(message_elements)} messages using: {selector}')
                break

        if not message_elements:
            self.logger.warning(f'No messages found in chat: {chat_name}')
            return messages

        for msg_elem in message_elements[-5:]:  # Check last 5 messages
            try:
                message_text = self._get_message_text(msg_elem)
                if not message_text:
                    continue

                message_text_lower = message_text.lower()

                # Create unique message ID
                msg_id = f"{chat_name}_{hash(message_text_lower)}"

                # Check if message contains keywords and hasn't been processed
                if any(kw in message_text_lower for kw in self.keywords) and msg_id not in self.processed_messages:
                    messages.append({
                        'chat': chat_name,
                        'text': message_text,
                        'timestamp': datetime.now().isoformat(),
                        'msg_id': msg_id
                    })
                    self.processed_messages.add(msg_id)
                    self.logger.info(f'Found keyword message from {chat_name}: "{message_text[:50]}..."')
            except Exception as e:
                self.logger.error(f'Error processing message in {chat_name}: {e}')
                continue

        return messages

    def create_action_file(self, message) -> Path:
        """
        Create action file for WhatsApp message.

        Args:
            message: Dictionary containing message data

        Returns:
            Path: Path to created action file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_chat_name = "".join(c for c in message['chat'] if c.isalnum() or c in (' ', '_')).strip()

        content = f"""---
type: whatsapp_message
from: {message['chat']}
received: {message['timestamp']}
priority: high
status: pending
---

## WhatsApp Message from {message['chat']}

**Message:**
{message['text']}

## Suggested Actions
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Add to calendar if needed
- [ ] Archive after processing

## Response Template
Reply to {message['chat']} on WhatsApp regarding their message.
"""

        filepath = self.needs_action / f'WHATSAPP_{timestamp}_{safe_chat_name}.md'
        filepath.write_text(content, encoding='utf-8')

        return filepath


def main():
    """Run the WhatsApp watcher."""
    import os
    from dotenv import load_dotenv

    load_dotenv()

    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')
    session_path = os.getenv('WHATSAPP_SESSION_PATH', './whatsapp_session')

    watcher = WhatsAppWatcher(vault_path, session_path)

    print(f"""
================================================================
         WhatsApp Watcher for AI Employee System
================================================================

[*] Monitoring WhatsApp for urgent messages...
[*] Keywords: {', '.join(watcher.keywords)}
[*] Vault: {vault_path}
[*] Check interval: {watcher.check_interval} seconds

[!] FIRST RUN: Browser will open - please scan QR code!
    After first scan, sessions will be saved automatically.

Press Ctrl+C to stop.
    """)

    watcher.run()


if __name__ == '__main__':
    main()

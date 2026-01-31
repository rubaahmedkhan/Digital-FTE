"""LinkedIn watcher for monitoring engagement and auto-posting."""

import json
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from base_watcher import BaseWatcher


class LinkedInWatcher(BaseWatcher):
    """Monitor LinkedIn and handle auto-posting for business."""

    def __init__(self, vault_path: str, session_path: str):
        """
        Initialize LinkedIn watcher.

        Args:
            vault_path: Path to the Obsidian vault
            session_path: Path to store browser session data
        """
        super().__init__(vault_path, check_interval=300)  # Check every 5 minutes
        self.session_path = Path(session_path)
        self.processed_posts = set()

        # Folders
        self.pending_posts_folder = self.vault_path / 'LinkedIn_Pending_Posts'
        self.posted_folder = self.vault_path / 'LinkedIn_Posted'

        # Ensure folders exist
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.pending_posts_folder.mkdir(parents=True, exist_ok=True)
        self.posted_folder.mkdir(parents=True, exist_ok=True)

        # Load history
        self.history_file = self.vault_path / '.linkedin_history.json'
        self._load_history()

    def _load_history(self):
        """Load previously processed posts."""
        if self.history_file.exists():
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.processed_posts = set(data.get('processed', []))
            except Exception as e:
                self.logger.warning(f'Could not load history: {e}')

    def _save_history(self):
        """Save processed posts to history file."""
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump({'processed': list(self.processed_posts)}, f)
        except Exception as e:
            self.logger.error(f'Could not save history: {e}')

    def check_for_updates(self) -> list:
        """
        Check for engagement on LinkedIn and pending posts to publish.

        Returns:
            list: List of actions to take
        """
        actions = []

        # 1. Check for pending posts to publish
        pending_posts = self._check_pending_posts()
        actions.extend(pending_posts)

        # 2. Monitor recent engagement (notifications)
        engagement = self._check_linkedin_engagement()
        actions.extend(engagement)

        return actions

    def _check_pending_posts(self) -> list:
        """Check for posts that need to be published."""
        pending_actions = []

        # Find all markdown files in pending posts folder
        for post_file in self.pending_posts_folder.glob('*.md'):
            if post_file.stem not in self.processed_posts:
                # Read the post content
                content = post_file.read_text(encoding='utf-8')

                # Check if it's approved (has 'status: approved' in frontmatter)
                if 'status: approved' in content.lower():
                    pending_actions.append({
                        'type': 'post',
                        'file': post_file,
                        'content': self._extract_post_content(content)
                    })
                    self.logger.info(f'Found approved post to publish: {post_file.name}')

        return pending_actions

    def _extract_post_content(self, markdown_content: str) -> str:
        """Extract the actual post content from markdown file."""
        lines = markdown_content.split('\n')
        in_frontmatter = False
        post_content = []

        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue

            if not in_frontmatter and line.strip():
                # Skip markdown headers
                if not line.startswith('#'):
                    post_content.append(line)

        return '\n'.join(post_content).strip()

    def _check_linkedin_engagement(self) -> list:
        """Monitor LinkedIn for important engagement."""
        engagement_items = []

        try:
            with sync_playwright() as p:
                self.logger.info('Checking LinkedIn engagement...')

                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/feed/', timeout=60000)

                # Check if logged in (quick check first)
                try:
                    page.wait_for_selector('button[aria-label*="Notifications"]', timeout=10000)
                except PlaywrightTimeoutError:
                    # Not logged in yet - check if login page is showing
                    login_form = page.query_selector('input[id="username"], input[name="session_key"], form.login__form')
                    if login_form:
                        self.logger.info('LinkedIn login page detected - waiting for manual login (2 minutes)...')
                        print('\n[!] Please log into LinkedIn in the browser window. You have 2 minutes.')
                        page.wait_for_selector('button[aria-label*="Notifications"]', timeout=120000)
                    else:
                        raise

                self.logger.info('LinkedIn logged in successfully')

                try:
                    # Click notifications
                    page.click('button[aria-label*="Notifications"]')
                    page.wait_for_timeout(2000)

                    # Get unread notifications
                    notifications = page.query_selector_all('li.notification-item--unseen')

                    for notif in notifications[:5]:  # Check top 5 unread
                        try:
                            text = notif.inner_text()
                            notif_id = hash(text)

                            if notif_id not in self.processed_posts:
                                # Check for important engagement (comments, messages, connection requests)
                                if any(keyword in text.lower() for keyword in ['commented', 'messaged', 'connection request', 'mentioned']):
                                    engagement_items.append({
                                        'type': 'engagement',
                                        'text': text,
                                        'timestamp': datetime.now().isoformat(),
                                        'notif_id': notif_id
                                    })
                                    self.processed_posts.add(str(notif_id))

                        except Exception as e:
                            self.logger.error(f'Error processing notification: {e}')

                except PlaywrightTimeoutError:
                    self.logger.warning('LinkedIn not logged in or timed out')

                browser.close()

        except Exception as e:
            self.logger.error(f'Error checking LinkedIn engagement: {e}')

        if engagement_items:
            self._save_history()

        return engagement_items

    def create_action_file(self, action) -> Path:
        """
        Create action file or publish post based on action type.

        Args:
            action: Dictionary containing action data

        Returns:
            Path: Path to created/moved file
        """
        if action['type'] == 'post':
            # Publish the post to LinkedIn
            return self._publish_post(action)
        elif action['type'] == 'engagement':
            # Create notification file
            return self._create_engagement_file(action)

        return None

    def _publish_post(self, action) -> Path:
        """Publish a post to LinkedIn."""
        post_file = action['file']
        post_content = action['content']

        try:
            with sync_playwright() as p:
                self.logger.info(f'Publishing post: {post_file.name}')
                self.logger.info(f'Post content length: {len(post_content)} chars')

                browser = p.chromium.launch_persistent_context(
                    str(self.session_path),
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )

                page = browser.pages[0] if browser.pages else browser.new_page()
                page.goto('https://www.linkedin.com/feed/', timeout=60000)

                # Wait for feed to load - try multiple selectors for "Start a post" button
                start_post_btn = None
                selectors = [
                    'button[aria-label*="Start a post"]',
                    'button[aria-label*="Create a post"]',
                    'button:has-text("Start a post")',
                    'button:has-text("Create a post")',
                    '.share-box-feed-entry__trigger',
                    'div[data-artdeco-is-focused] button',
                ]

                for selector in selectors:
                    try:
                        start_post_btn = page.wait_for_selector(selector, timeout=5000)
                        if start_post_btn:
                            self.logger.info(f'Found post button with selector: {selector}')
                            break
                    except PlaywrightTimeoutError:
                        continue

                if not start_post_btn:
                    raise Exception('Could not find "Start a post" button - LinkedIn UI may have changed')

                # Click "Start a post"
                start_post_btn.click()
                page.wait_for_timeout(3000)

                # Type the post content - try multiple editor selectors
                editor = None
                editor_selectors = [
                    'div[role="textbox"]',
                    'div[contenteditable="true"]',
                    '.ql-editor',
                ]

                for selector in editor_selectors:
                    try:
                        editor = page.wait_for_selector(selector, timeout=5000)
                        if editor:
                            self.logger.info(f'Found editor with selector: {selector}')
                            break
                    except PlaywrightTimeoutError:
                        continue

                if not editor:
                    raise Exception('Could not find post editor')

                # Click editor and type content using keyboard for reliability
                editor.click()
                page.wait_for_timeout(500)
                page.keyboard.insert_text(post_content)
                page.wait_for_timeout(2000)

                # Click Post button - try multiple selectors
                post_btn = None
                post_btn_selectors = [
                    'button[aria-label*="Post"]:not([aria-label*="Start"])',
                    'button.share-actions__primary-action',
                    'button:has-text("Post"):visible',
                ]

                for selector in post_btn_selectors:
                    try:
                        post_btn = page.wait_for_selector(selector, timeout=5000)
                        if post_btn and post_btn.is_enabled():
                            self.logger.info(f'Found Post button with selector: {selector}')
                            break
                    except PlaywrightTimeoutError:
                        continue

                if not post_btn:
                    raise Exception('Could not find Post/Submit button')

                post_btn.click()
                page.wait_for_timeout(5000)

                self.logger.info('Post published successfully!')

                browser.close()

                # Move file to posted folder
                posted_file = self.posted_folder / f'POSTED_{datetime.now().strftime("%Y%m%d_%H%M%S")}_{post_file.name}'
                post_file.rename(posted_file)

                # Mark as processed
                self.processed_posts.add(post_file.stem)
                self._save_history()

                return posted_file

        except Exception as e:
            self.logger.error(f'Error publishing post: {e}')
            # Create error notification
            error_file = self.needs_action / f'LINKEDIN_POST_ERROR_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'
            error_file.write_text(f"""---
type: linkedin_error
status: pending
---

## LinkedIn Post Publishing Failed

**Error:** {str(e)}

**Post file:** {post_file.name}

**Action Required:** Check LinkedIn login and try again manually.
""", encoding='utf-8')
            return error_file

    def _create_engagement_file(self, engagement) -> Path:
        """Create notification file for LinkedIn engagement."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

        content = f"""---
type: linkedin_engagement
received: {engagement['timestamp']}
priority: medium
status: pending
---

## LinkedIn Engagement Notification

**Notification:**
{engagement['text']}

## Suggested Actions
- [ ] Respond to engagement
- [ ] Follow up if needed
- [ ] Archive after processing
"""

        filepath = self.needs_action / f'LINKEDIN_{timestamp}.md'
        filepath.write_text(content, encoding='utf-8')

        return filepath


class _ApprovedPostHandler(FileSystemEventHandler):
    """Watchdog handler that triggers instant posting when a file is modified."""

    def __init__(self, watcher):
        super().__init__()
        self.watcher = watcher

    def on_modified(self, event):
        if event.is_directory or not event.src_path.endswith('.md'):
            return

        post_file = Path(event.src_path)
        try:
            content = post_file.read_text(encoding='utf-8')
            if 'status: approved' in content.lower() and post_file.stem not in self.watcher.processed_posts:
                self.watcher.logger.info(f'Instant trigger: approved post detected - {post_file.name}')
                print(f'\n>> Approved post detected: {post_file.name} - publishing now...')
                post_content = self.watcher._extract_post_content(content)
                action = {'type': 'post', 'file': post_file, 'content': post_content}
                result = self.watcher._publish_post(action)
                if result:
                    self.watcher.logger.info(f'Instant post result: {result.name}')
        except Exception as e:
            self.watcher.logger.error(f'Instant post handler error: {e}')


def main():
    """Run the LinkedIn watcher."""
    import os
    from dotenv import load_dotenv

    load_dotenv()

    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')
    session_path = os.getenv('LINKEDIN_SESSION_PATH', './linkedin_session')

    watcher = LinkedInWatcher(vault_path, session_path)

    # Start watchdog for instant posting when a file is approved
    observer = Observer()
    handler = _ApprovedPostHandler(watcher)
    observer.schedule(handler, str(watcher.pending_posts_folder), recursive=False)
    observer.start()

    print(f"""
==========================================================
         LinkedIn Watcher & Auto-Poster System
==========================================================

[*] Monitoring LinkedIn engagement...
[*] Auto-posting approved content...
[>] Vault: {vault_path}
[>] Pending Posts: {watcher.pending_posts_folder}
[>] Check interval: {watcher.check_interval} seconds
[!] Instant posting: ACTIVE (watchdog monitoring)

[!] FIRST RUN: Browser will open - please log into LinkedIn!
    Sessions will be saved automatically after first login.

[*] To post on LinkedIn:
    1. Create a markdown file in LinkedIn_Pending_Posts/
    2. Add 'status: approved' in the frontmatter
    3. Post will be published INSTANTLY!

Press Ctrl+C to stop.
    """)

    try:
        watcher.run()
    finally:
        observer.stop()
        observer.join()


if __name__ == '__main__':
    main()

"""Gmail watcher for monitoring important emails."""

import os
import base64
from pathlib import Path
from datetime import datetime
from email.utils import parsedate_to_datetime

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

from base_watcher import BaseWatcher


# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


class GmailWatcher(BaseWatcher):
    """Watcher for monitoring Gmail for important/urgent emails."""

    def __init__(self, vault_path: str, credentials_path: str, token_path: str = None):
        """
        Initialize Gmail watcher.

        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to Gmail OAuth2 credentials JSON
            token_path: Path to store/load token (default: token.json in same dir)
        """
        super().__init__(vault_path, check_interval=120)  # Check every 2 minutes

        self.credentials_path = Path(credentials_path)
        self.token_path = Path(token_path) if token_path else Path('token.json')
        self.service = None
        self.processed_ids = set()

        # Authenticate and build service
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Gmail API using OAuth2."""
        creds = None

        # Load existing token if available
        if self.token_path.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
                self.logger.info('Loaded existing credentials')
            except Exception as e:
                self.logger.warning(f'Failed to load existing credentials: {e}')

        # Refresh or get new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    self.logger.info('Refreshed expired credentials')
                except Exception as e:
                    self.logger.warning(f'Failed to refresh credentials: {e}')
                    creds = None

            if not creds:
                # Start OAuth2 flow
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), SCOPES
                )
                creds = flow.run_local_server(port=0)
                self.logger.info('Obtained new credentials')

            # Save credentials for future use
            with open(self.token_path, 'w') as token:
                token.write(creds.to_json())
                self.logger.info(f'Saved credentials to {self.token_path}')

        # Build Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info('Gmail service initialized successfully')

    def check_for_updates(self) -> list:
        """
        Check for new unread important emails.

        Returns:
            list: List of message dictionaries
        """
        try:
            # Query for unread important emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important'
            ).execute()

            messages = results.get('messages', [])

            # Filter out already processed messages
            new_messages = [m for m in messages if m['id'] not in self.processed_ids]

            return new_messages

        except Exception as e:
            self.logger.error(f'Error checking for updates: {e}')
            return []

    def create_action_file(self, message) -> Path:
        """
        Create an action file for an email message.

        Args:
            message: Gmail message object with 'id' field

        Returns:
            Path: Path to created action file
        """
        try:
            # Get full message details
            msg = self.service.users().messages().get(
                userId='me',
                id=message['id'],
                format='full'
            ).execute()

            # Extract headers
            headers = {h['name']: h['value'] for h in msg['payload']['headers']}

            sender = headers.get('From', 'Unknown')
            subject = headers.get('Subject', 'No Subject')
            date_str = headers.get('Date', '')

            # Parse date
            try:
                if date_str:
                    email_date = parsedate_to_datetime(date_str)
                    received_time = email_date.isoformat()
                else:
                    received_time = datetime.now().isoformat()
            except:
                received_time = datetime.now().isoformat()

            # Get email body
            body = self._get_email_body(msg)

            # Create markdown content
            content = f'''---
type: email
from: {sender}
subject: {subject}
received: {received_time}
priority: high
status: pending
message_id: {message['id']}
---

## Email Details

**From:** {sender}
**Subject:** {subject}
**Received:** {received_time}

## Email Content

{body}

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Create follow-up task
- [ ] Archive after processing

## Notes

*Add any notes or context here*
'''

            # Create filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'EMAIL_{timestamp}_{message["id"][:8]}.md'
            filepath = self.needs_action / filename

            # Write file
            filepath.write_text(content, encoding='utf-8')

            # Mark as processed
            self.processed_ids.add(message['id'])

            return filepath

        except Exception as e:
            self.logger.error(f'Error creating action file: {e}', exc_info=True)
            raise

    def _get_email_body(self, msg) -> str:
        """
        Extract email body from message payload.

        Args:
            msg: Gmail message object

        Returns:
            str: Email body text
        """
        try:
            # Try to get snippet first (preview text)
            snippet = msg.get('snippet', '')

            # Try to get full body
            payload = msg.get('payload', {})

            # Check for simple text body
            if 'body' in payload and payload['body'].get('data'):
                body_data = payload['body']['data']
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                return body

            # Check for multipart message
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        if 'data' in part['body']:
                            body_data = part['body']['data']
                            body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                            return body

            # Fallback to snippet
            return snippet

        except Exception as e:
            self.logger.warning(f'Error extracting email body: {e}')
            return msg.get('snippet', '[Email body could not be extracted]')


def main():
    """Main entry point for Gmail watcher."""
    import sys

    # Get vault path from environment or command line
    vault_path = os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault')

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]

    # Credentials path
    credentials_path = os.getenv(
        'GMAIL_CREDENTIALS',
        r'D:\DigitalEmploy\client_secret_483756140400-8ivo73bj3veeft4qije6n6ti4r1ft86b.apps.googleusercontent.com.json'
    )

    print(f'Starting Gmail Watcher')
    print(f'Vault Path: {vault_path}')
    print(f'Credentials: {credentials_path}')
    print(f'Press Ctrl+C to stop\n')

    # Create and run watcher
    watcher = GmailWatcher(vault_path, credentials_path)
    watcher.run()


if __name__ == '__main__':
    main()

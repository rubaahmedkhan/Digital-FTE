"""Email processor that uses Gemini API to draft responses."""

import os
import re
from pathlib import Path
from datetime import datetime
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class EmailProcessor:
    """Process emails and generate draft responses using Gemini AI."""

    def __init__(self, vault_path: str):
        """
        Initialize email processor.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'

        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.pending_approval.mkdir(parents=True, exist_ok=True)

        # Initialize Gemini API client
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable not set")

        # Initialize Gemini client with API key
        self.client = genai.Client(api_key=api_key)
        self.model_name = 'gemini-2.5-flash'  # Latest free tier model

    def get_pending_emails(self, limit: int = 2) -> list:
        """
        Get pending emails from Needs_Action folder.

        Args:
            limit: Maximum number of emails to process

        Returns:
            list: List of email file paths
        """
        # Get all email files
        email_files = sorted(
            self.needs_action.glob('EMAIL_*.md'),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )

        # Filter out test emails
        email_files = [f for f in email_files if 'test' not in f.name.lower()]

        return email_files[:limit]

    def parse_email(self, filepath: Path) -> dict:
        """
        Parse email markdown file.

        Args:
            filepath: Path to email file

        Returns:
            dict: Email metadata and content
        """
        content = filepath.read_text(encoding='utf-8')

        # Extract metadata
        email_data = {}

        # Parse frontmatter
        frontmatter_match = re.search(r'---\n(.*?)\n---', content, re.DOTALL)
        if frontmatter_match:
            for line in frontmatter_match.group(1).split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    email_data[key.strip()] = value.strip()

        # Extract email content section
        content_match = re.search(r'## Email Content\n\n(.*?)(?=\n##|$)', content, re.DOTALL)
        if content_match:
            email_data['body'] = content_match.group(1).strip()

        email_data['filepath'] = filepath
        email_data['filename'] = filepath.name

        return email_data

    def generate_response(self, email_data: dict) -> str:
        """
        Generate email response using Gemini API.

        Args:
            email_data: Parsed email data

        Returns:
            str: Generated response text
        """
        # Create prompt for Gemini
        prompt = f"""You are an AI assistant helping to draft email responses.

Email Details:
From: {email_data.get('from', 'Unknown')}
Subject: {email_data.get('subject', 'No Subject')}
Received: {email_data.get('received', 'Unknown')}

Email Content:
{email_data.get('body', 'No content')}

---

Please analyze this email and provide:
1. A brief summary of what the email is about
2. Recommended action (reply, archive, ignore, take action, etc.)
3. If a reply is needed, draft a professional response

Keep your response concise and actionable."""

        try:
            # Call Gemini API with new client
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt
            )
            return response.text

        except Exception as e:
            return f"Error generating response: {str(e)}"

    def save_draft_response(self, email_data: dict, response: str) -> Path:
        """
        Save draft response to Pending_Approval folder.

        Args:
            email_data: Original email data
            response: Generated response

        Returns:
            Path: Path to saved draft file
        """
        # Create draft filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        message_id = email_data.get('message_id', 'unknown')[:8]
        draft_filename = f'DRAFT_RESPONSE_{timestamp}_{message_id}.md'
        draft_path = self.pending_approval / draft_filename

        # Create draft content
        draft_content = f"""---
type: draft_response
original_email: {email_data.get('filename', 'unknown')}
from_sender: {email_data.get('from', 'Unknown')}
subject: {email_data.get('subject', 'No Subject')}
created: {datetime.now().isoformat()}
status: pending_review
---

## Original Email

**From:** {email_data.get('from', 'Unknown')}
**Subject:** {email_data.get('subject', 'No Subject')}
**Received:** {email_data.get('received', 'Unknown')}

### Original Content:
{email_data.get('body', 'No content')}

---

## AI-Generated Response

{response}

---

## Actions

- [ ] Review and approve response
- [ ] Edit response if needed
- [ ] Send email
- [ ] Archive original email
- [ ] Mark as completed

## Notes

*Add any additional notes or modifications here*
"""

        # Write file
        draft_path.write_text(draft_content, encoding='utf-8')

        return draft_path

    def process_emails(self, limit: int = 2):
        """
        Process pending emails and generate draft responses.

        Args:
            limit: Maximum number of emails to process
        """
        print(f'\n{"="*60}')
        print(f'Email Processor - Starting')
        print(f'{"="*60}\n')

        # Get pending emails
        emails = self.get_pending_emails(limit)

        if not emails:
            print('No pending emails to process.\n')
            return

        print(f'Found {len(emails)} email(s) to process:\n')

        # Process each email
        for i, email_file in enumerate(emails, 1):
            try:
                print(f'[{i}/{len(emails)}] Processing: {email_file.name}')

                # Parse email
                email_data = self.parse_email(email_file)
                print(f'  From: {email_data.get("from", "Unknown")}')
                print(f'  Subject: {email_data.get("subject", "No Subject")}')

                # Generate response
                print(f'  Generating response with Claude...')
                response = self.generate_response(email_data)

                # Save draft
                draft_path = self.save_draft_response(email_data, response)
                print(f'  [OK] Draft saved: {draft_path.name}')
                print()

            except Exception as e:
                print(f'  [ERROR] Error processing email: {e}')
                print()

        print(f'{"="*60}')
        print(f'Processing complete! Check Pending_Approval folder.')
        print(f'{"="*60}\n')


def main():
    """Main entry point."""
    import sys

    # Get vault path
    vault_path = os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault')

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]

    # Get number of emails to process
    limit = 2
    if len(sys.argv) > 2:
        try:
            limit = int(sys.argv[2])
        except ValueError:
            print(f'Invalid limit: {sys.argv[2]}, using default: 2')

    try:
        processor = EmailProcessor(vault_path)
        processor.process_emails(limit)
    except Exception as e:
        print(f'Error: {e}')
        sys.exit(1)


if __name__ == '__main__':
    main()

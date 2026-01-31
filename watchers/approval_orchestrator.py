"""Human-in-the-Loop approval workflow orchestrator."""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv


class ApprovalOrchestrator:
    """Manage human approval workflow for sensitive actions."""

    def __init__(self, vault_path: str):
        """Initialize the approval orchestrator."""
        load_dotenv()

        self.vault_path = Path(vault_path)
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'

        # Ensure folders exist
        self.pending_approval.mkdir(parents=True, exist_ok=True)
        self.approved.mkdir(parents=True, exist_ok=True)
        self.rejected.mkdir(parents=True, exist_ok=True)
        self.done.mkdir(parents=True, exist_ok=True)

        self.logger = self._setup_logging()

    def _setup_logging(self):
        """Setup logging."""
        import logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        return logging.getLogger(self.__class__.__name__)

    def create_approval_request(
        self,
        action_type: str,
        details: Dict,
        reason: str,
        priority: str = 'medium',
        expires_hours: int = 24
    ) -> Path:
        """
        Create an approval request file.

        Args:
            action_type: Type of action (payment, email, post, etc.)
            details: Dictionary with action details
            reason: Why this action is being requested
            priority: low, medium, high, critical
            expires_hours: Hours until approval expires

        Returns:
            Path: Path to created approval request file
        """
        timestamp = datetime.now()
        expires = timestamp + timedelta(hours=expires_hours)

        # Format details nicely
        details_text = "\n".join([f"- **{k}:** {v}" for k, v in details.items()])

        content = f"""---
type: approval_request
action: {action_type}
created: {timestamp.isoformat()}
expires: {expires.isoformat()}
status: pending
priority: {priority}
---

# Approval Request: {action_type.title()}

## Details
{details_text}

## Reason
{reason}

## Priority
**{priority.upper()}**

## Expiration
This request expires at {expires.strftime('%Y-%m-%d %H:%M:%S')}

---

## To Approve
✅ Move this file to the `/Approved` folder

## To Reject
❌ Move this file to the `/Rejected` folder

## Notes
Add any notes or modifications below:

"""

        filename = f"{action_type.upper()}_{timestamp.strftime('%Y%m%d_%H%M%S')}.md"
        filepath = self.pending_approval / filename
        filepath.write_text(content, encoding='utf-8')

        self.logger.info(f"✅ Approval request created: {filename}")
        return filepath

    def check_expired_requests(self):
        """Check for and handle expired approval requests."""
        now = datetime.now()
        expired_count = 0

        for file in self.pending_approval.glob('*.md'):
            try:
                content = file.read_text(encoding='utf-8')
                metadata = self._parse_frontmatter(content)

                expires_str = metadata.get('expires')
                if expires_str:
                    expires = datetime.fromisoformat(expires_str)

                    if now > expires:
                        # Move to rejected as expired
                        expired_file = self.rejected / f"EXPIRED_{file.name}"
                        file.rename(expired_file)
                        expired_count += 1
                        self.logger.warning(f"⏰ Expired approval request: {file.name}")

            except Exception as e:
                self.logger.error(f"Error checking expiration for {file.name}: {e}")

        if expired_count > 0:
            self.logger.info(f"⏰ Moved {expired_count} expired requests to Rejected")

    def _parse_frontmatter(self, content: str) -> Dict:
        """Parse YAML frontmatter from markdown."""
        metadata = {}
        lines = content.split('\n')
        in_frontmatter = False

        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue

            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()

        return metadata

    def process_approved_requests(self):
        """Process approved requests and execute actions."""
        processed_count = 0

        for file in self.approved.glob('*.md'):
            try:
                content = file.read_text(encoding='utf-8')
                metadata = self._parse_frontmatter(content)

                action_type = metadata.get('action', 'unknown')
                self.logger.info(f"Processing approved action: {action_type} from {file.name}")

                # Execute based on action type
                success = self._execute_action(action_type, content, metadata)

                if success:
                    # Move to done
                    done_file = self.done / f"COMPLETED_{file.name}"
                    file.rename(done_file)
                    processed_count += 1
                    self.logger.info(f"✅ Completed: {file.name}")
                else:
                    # Move back to pending with error note
                    error_file = self.pending_approval / f"ERROR_{file.name}"
                    file.rename(error_file)
                    self.logger.error(f"❌ Failed to execute: {file.name}")

            except Exception as e:
                self.logger.error(f"Error processing {file.name}: {e}")

        if processed_count > 0:
            self.logger.info(f"✅ Processed {processed_count} approved requests")

        return processed_count

    def _execute_action(self, action_type: str, content: str, metadata: Dict) -> bool:
        """
        Execute the approved action.

        Args:
            action_type: Type of action to execute
            content: Full file content
            metadata: Parsed frontmatter

        Returns:
            bool: Success status
        """
        # This is a placeholder - actual execution would call MCP tools
        # or other automation based on action type

        self.logger.info(f"Executing action: {action_type}")

        # For now, just log and mark as success
        # In production, this would:
        # - Call MCP email server for 'email' actions
        # - Trigger payment API for 'payment' actions
        # - Post to social media for 'post' actions
        # etc.

        return True

    def process_rejected_requests(self):
        """Log rejected requests for audit trail."""
        for file in self.rejected.glob('*.md'):
            if not file.stem.startswith('LOGGED_'):
                # Just rename to mark as logged
                logged_file = self.rejected / f"LOGGED_{file.name}"
                file.rename(logged_file)
                self.logger.info(f"📝 Logged rejection: {file.name}")

    def run_continuous(self, check_interval: int = 60):
        """
        Run continuous approval processing loop.

        Args:
            check_interval: Seconds between checks
        """
        self.logger.info("🔄 Starting approval orchestrator...")
        self.logger.info(f"📂 Watching: {self.vault_path}")
        self.logger.info(f"⏱️  Check interval: {check_interval} seconds")

        print(f"""
╔════════════════════════════════════════════════════════════╗
║         Human-in-the-Loop Approval Orchestrator            ║
╚════════════════════════════════════════════════════════════╝

✅ Monitoring approval workflow...

Folders:
  📋 Pending: {self.pending_approval}
  ✅ Approved: {self.approved}
  ❌ Rejected: {self.rejected}
  ✔️  Done: {self.done}

Press Ctrl+C to stop.
        """)

        while True:
            try:
                # Check for expired requests
                self.check_expired_requests()

                # Process approved requests
                self.process_approved_requests()

                # Log rejected requests
                self.process_rejected_requests()

                time.sleep(check_interval)

            except KeyboardInterrupt:
                self.logger.info("Stopping approval orchestrator...")
                break
            except Exception as e:
                self.logger.error(f"Error in approval loop: {e}")
                time.sleep(check_interval)


def main():
    """CLI for approval orchestrator."""
    import sys

    load_dotenv()
    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')

    orchestrator = ApprovalOrchestrator(vault_path)

    # Check for command line options
    if '--create' in sys.argv:
        # Example: Create a test approval request
        orchestrator.create_approval_request(
            action_type='email',
            details={
                'To': 'example@example.com',
                'Subject': 'Test Email',
                'Body': 'This is a test email requiring approval'
            },
            reason='Testing approval workflow',
            priority='low'
        )
        print("\n✅ Test approval request created in Pending_Approval folder")
        sys.exit(0)

    # Run continuous monitoring
    check_interval = 60
    if '--interval' in sys.argv:
        idx = sys.argv.index('--interval')
        if idx + 1 < len(sys.argv):
            check_interval = int(sys.argv[idx + 1])

    orchestrator.run_continuous(check_interval=check_interval)


if __name__ == '__main__':
    main()

"""Automated email responder that monitors Needs_Action and processes emails."""

import os
import sys
import time
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from email_processor import EmailProcessor


class EmailAutoResponderHandler(FileSystemEventHandler):
    """Handler for automatically processing new emails."""

    def __init__(self, vault_path: str):
        """
        Initialize the handler.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.processor = EmailProcessor(vault_path)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)

        # Track recently processed files to avoid duplicates
        self.processing = False
        self.last_process_time = 0
        self.cooldown = 5  # seconds between processing runs

    def on_created(self, event):
        """
        Handle file creation events.

        Args:
            event: File system event
        """
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Only process EMAIL files
        if not source.name.startswith('EMAIL_'):
            return

        # Ignore test emails
        if 'test' in source.name.lower():
            self.logger.info(f'Ignoring test email: {source.name}')
            return

        # Ignore temporary files
        if source.name.startswith('.') or source.name.startswith('~') or '.tmp' in source.name:
            return

        self.logger.info(f'New email detected: {source.name}')
        self.trigger_processing()

    def trigger_processing(self):
        """Trigger email processing with cooldown."""
        current_time = time.time()

        # Check cooldown
        if current_time - self.last_process_time < self.cooldown:
            self.logger.debug('Skipping processing (cooldown active)')
            return

        # Check if already processing
        if self.processing:
            self.logger.debug('Already processing emails')
            return

        try:
            self.processing = True
            self.last_process_time = current_time

            self.logger.info('Triggering automatic email processing...')
            self.processor.process_emails(limit=2)
            self.logger.info('Email processing completed')

        except Exception as e:
            self.logger.error(f'Error during email processing: {e}', exc_info=True)

        finally:
            self.processing = False


class AutoEmailResponder:
    """Automated email responder that monitors and processes emails."""

    def __init__(self, vault_path: str):
        """
        Initialize auto email responder.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'

        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)

        # Create event handler and observer
        self.event_handler = EmailAutoResponderHandler(vault_path)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, str(self.needs_action), recursive=False)

    def run(self):
        """Start the auto responder."""
        self.logger.info('='*60)
        self.logger.info('Auto Email Responder - Starting')
        self.logger.info('='*60)
        self.logger.info(f'Monitoring: {self.needs_action}')
        self.logger.info('Claude will automatically draft responses for new emails')
        self.logger.info('Responses saved to: Pending_Approval folder')
        self.logger.info('Press Ctrl+C to stop')
        self.logger.info('='*60)
        print()

        # Process existing emails on startup
        try:
            self.logger.info('Processing existing emails on startup...')
            processor = EmailProcessor(str(self.vault_path))
            processor.process_emails(limit=2)
        except Exception as e:
            self.logger.error(f'Error during startup processing: {e}')

        # Start watching
        self.observer.start()

        try:
            while self.observer.is_alive():
                self.observer.join(1)
        except KeyboardInterrupt:
            self.logger.info('Auto responder stopped by user')
            self.observer.stop()

        self.observer.join()


def main():
    """Main entry point."""
    # Get vault path
    vault_path = os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault')

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]

    print(f'Starting Auto Email Responder (Claude Code)')
    print(f'Vault Path: {vault_path}')
    print(f'Monitoring: {Path(vault_path) / "Needs_Action"}')
    print(f'Press Ctrl+C to stop\n')

    # Create and run responder
    responder = AutoEmailResponder(vault_path)
    responder.run()


if __name__ == '__main__':
    main()

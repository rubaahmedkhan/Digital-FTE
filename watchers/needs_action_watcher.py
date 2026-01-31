"""Needs Action folder watcher for notifying about new tasks."""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Try to import Windows toast notifications
try:
    from windows_toasts import Toast, WindowsToaster, ToastDisplayImage
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False
    print("Warning: windows-toasts not available. Install with: uv add windows-toasts")


class NeedsActionHandler(FileSystemEventHandler):
    """Handler for file system events in the Needs_Action folder."""

    def __init__(self, vault_path: str):
        """
        Initialize the handler.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'

        # Ensure directory exists
        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)

        # Initialize toast notifier
        if NOTIFICATIONS_AVAILABLE:
            self.toaster = WindowsToaster('Claude Code - AI Employee')
            self.logger.info('Windows toast notifications enabled')
        else:
            self.toaster = None
            self.logger.warning('Notifications disabled - windows-toasts not available')

        # Track recently processed files to avoid duplicate notifications
        self.recent_files = set()

    def on_created(self, event):
        """
        Handle file creation events.

        Args:
            event: File system event
        """
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Ignore temporary files and hidden files
        if source.name.startswith('.') or source.name.startswith('~'):
            return

        # Avoid duplicate notifications
        if source.name in self.recent_files:
            return

        try:
            self.logger.info(f'New file detected in Needs_Action: {source.name}')
            self.recent_files.add(source.name)
            self.send_notification(source)
        except Exception as e:
            self.logger.error(f'Error processing file {source.name}: {e}', exc_info=True)

    def send_notification(self, filepath: Path):
        """
        Send a desktop notification about the new file.

        Args:
            filepath: Path to the new file
        """
        # Determine notification type based on filename
        if filepath.name.startswith('EMAIL_'):
            notification_type = 'New Email'
            icon = '📧'
        elif filepath.suffix == '.md' and not filepath.name.startswith('EMAIL_'):
            notification_type = 'New File'
            icon = '📄'
        else:
            notification_type = 'New Item'
            icon = '📋'

        # Create notification message
        title = f'{icon} {notification_type} - Action Required'
        message = f'New item in Needs_Action:\n{filepath.name}'

        # Log notification
        self.logger.info(f'Notification: {title} - {filepath.name}')

        # Send Windows toast notification
        if self.toaster:
            try:
                toast = Toast()
                toast.text_fields = [title, message]
                toast.on_activated = lambda args: self._on_notification_click(filepath)
                self.toaster.show_toast(toast)
            except Exception as e:
                self.logger.error(f'Error sending notification: {e}')
        else:
            # Fallback: print to console
            print(f'\n{"="*60}')
            print(f'{title}')
            print(f'{message}')
            print(f'{"="*60}\n')

    def _on_notification_click(self, filepath: Path):
        """
        Handle notification click event.

        Args:
            filepath: Path to the file
        """
        self.logger.info(f'Notification clicked for: {filepath.name}')
        # Could potentially open the file or folder here
        # os.startfile(str(filepath.parent))


class NeedsActionWatcher:
    """Watcher for monitoring the Needs_Action folder for new items."""

    def __init__(self, vault_path: str):
        """
        Initialize Needs Action watcher.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'

        # Ensure Needs_Action exists
        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)

        # Create event handler and observer
        self.event_handler = NeedsActionHandler(vault_path)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, str(self.needs_action), recursive=False)

    def run(self):
        """Start the watcher."""
        self.logger.info('Starting Needs_Action Watcher')
        self.logger.info(f'Monitoring: {self.needs_action}')
        self.logger.info('You will be notified when new items arrive')
        self.logger.info('Press Ctrl+C to stop\n')

        self.observer.start()

        try:
            while self.observer.is_alive():
                self.observer.join(1)
        except KeyboardInterrupt:
            self.logger.info('Watcher stopped by user')
            self.observer.stop()

        self.observer.join()


def main():
    """Main entry point for Needs_Action watcher."""
    # Get vault path from environment or command line
    vault_path = os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault')

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]

    print(f'Starting Needs_Action Watcher (Claude Code Notifier)')
    print(f'Vault Path: {vault_path}')
    print(f'Monitoring: {Path(vault_path) / "Needs_Action"}')
    print(f'Press Ctrl+C to stop\n')

    # Create and run watcher
    watcher = NeedsActionWatcher(vault_path)
    watcher.run()


if __name__ == '__main__':
    main()

"""File system watcher for monitoring the Inbox folder."""

import os
import shutil
import logging
from pathlib import Path
from datetime import datetime

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class InboxFileHandler(FileSystemEventHandler):
    """Handler for file system events in the Inbox folder."""

    def __init__(self, vault_path: str):
        """
        Initialize the file handler.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'

        # Ensure directories exist
        self.inbox.mkdir(parents=True, exist_ok=True)
        self.needs_action.mkdir(parents=True, exist_ok=True)

        # Set up logging
        self.logger = logging.getLogger(self.__class__.__name__)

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

        # Ignore markdown files (they might be created by the AI)
        if source.suffix == '.md':
            self.logger.info(f'Ignoring markdown file: {source.name}')
            return

        try:
            self.logger.info(f'New file detected: {source.name}')
            self.process_file(source)
        except Exception as e:
            self.logger.error(f'Error processing file {source.name}: {e}', exc_info=True)

    def process_file(self, source: Path):
        """
        Process a new file in the Inbox.

        Args:
            source: Path to the source file
        """
        # Wait a moment to ensure file is fully written
        import time
        time.sleep(1)

        # Copy file to Needs_Action
        dest = self.needs_action / source.name

        # Handle duplicate filenames
        counter = 1
        while dest.exists():
            stem = source.stem
            suffix = source.suffix
            dest = self.needs_action / f'{stem}_{counter}{suffix}'
            counter += 1

        shutil.copy2(source, dest)
        self.logger.info(f'Copied file to: {dest.name}')

        # Create metadata file
        self.create_metadata(source, dest)

        # Delete original from Inbox
        try:
            source.unlink()
            self.logger.info(f'Removed file from Inbox: {source.name}')
        except Exception as e:
            self.logger.warning(f'Could not remove original file: {e}')

    def create_metadata(self, source: Path, dest: Path):
        """
        Create a metadata markdown file for the processed file.

        Args:
            source: Original source path
            dest: Destination path in Needs_Action
        """
        try:
            # Get file stats
            stats = source.stat()
            file_size = stats.st_size
            created_time = datetime.fromtimestamp(stats.st_ctime).isoformat()

            # Format file size
            size_str = self._format_size(file_size)

            # Create metadata content
            content = f'''---
type: file_drop
original_name: {source.name}
size: {file_size}
size_readable: {size_str}
created: {created_time}
processed: {datetime.now().isoformat()}
status: pending
---

## File Information

**Original Name:** {source.name}
**File Type:** {source.suffix.upper()[1:] if source.suffix else 'Unknown'}
**Size:** {size_str}
**Location:** `{dest.relative_to(self.vault_path)}`

## Suggested Actions

- [ ] Review file contents
- [ ] Categorize and file appropriately
- [ ] Extract important information
- [ ] Create follow-up tasks if needed
- [ ] Move to Done when processed

## Notes

*Add any notes or context about this file here*
'''

            # Create metadata file
            meta_path = dest.with_suffix(dest.suffix + '.md')
            meta_path.write_text(content, encoding='utf-8')
            self.logger.info(f'Created metadata file: {meta_path.name}')

        except Exception as e:
            self.logger.error(f'Error creating metadata: {e}', exc_info=True)

    @staticmethod
    def _format_size(size_bytes: int) -> str:
        """
        Format file size in human-readable format.

        Args:
            size_bytes: Size in bytes

        Returns:
            str: Formatted size string
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f'{size_bytes:.2f} {unit}'
            size_bytes /= 1024.0
        return f'{size_bytes:.2f} PB'


class FileSystemWatcher:
    """Watcher for monitoring the Inbox folder for new files."""

    def __init__(self, vault_path: str):
        """
        Initialize file system watcher.

        Args:
            vault_path: Path to Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'

        # Ensure Inbox exists
        self.inbox.mkdir(parents=True, exist_ok=True)

        # Set up logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(self.__class__.__name__)

        # Create event handler and observer
        self.event_handler = InboxFileHandler(vault_path)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, str(self.inbox), recursive=False)

    def run(self):
        """Start the file system watcher."""
        self.logger.info('Starting File System Watcher')
        self.logger.info(f'Monitoring: {self.inbox}')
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
    """Main entry point for file system watcher."""
    import sys

    # Get vault path from environment or command line
    vault_path = os.getenv('VAULT_PATH', r'D:\DigitalEmploy\AI_Employee_Vault')

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]

    print(f'Starting File System Watcher')
    print(f'Vault Path: {vault_path}')
    print(f'Inbox Folder: {Path(vault_path) / "Inbox"}')
    print(f'Press Ctrl+C to stop\n')

    # Create and run watcher
    watcher = FileSystemWatcher(vault_path)
    watcher.run()


if __name__ == '__main__':
    main()

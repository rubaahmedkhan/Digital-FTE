"""LinkedIn post generator using Gemini AI."""

import os
import google.generativeai as genai
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv


class LinkedInPostGenerator:
    """Generate LinkedIn posts about business using AI."""

    def __init__(self, vault_path: str):
        """Initialize the post generator."""
        load_dotenv()

        self.vault_path = Path(vault_path)
        self.pending_folder = self.vault_path / 'LinkedIn_Pending_Posts'
        self.company_handbook = self.vault_path / 'Company_Handbook.md'

        # Configure Gemini
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError('GEMINI_API_KEY not found in environment variables')

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')

        # Ensure folder exists
        self.pending_folder.mkdir(parents=True, exist_ok=True)

    def _read_company_info(self) -> str:
        """Read company information from handbook."""
        if self.company_handbook.exists():
            return self.company_handbook.read_text(encoding='utf-8')
        return "No company information available"

    def generate_post(self, topic: str = None, auto_approve: bool = False) -> Path:
        """
        Generate a LinkedIn post about the business.

        Args:
            topic: Specific topic to write about (optional)
            auto_approve: If True, set status to approved immediately

        Returns:
            Path: Path to the generated post file
        """
        company_info = self._read_company_info()

        prompt = f"""Based on the following company information, write an engaging LinkedIn post for business promotion.

Company Information:
{company_info}

Requirements:
- Write a professional yet engaging post (150-200 words)
- Include relevant hashtags (3-5)
- Focus on value proposition or recent achievements
- Make it authentic and conversational
- DO NOT include any markdown formatting, headers, or frontmatter
- ONLY return the post content itself
{"- Topic to focus on: " + topic if topic else "- Choose an interesting aspect of the business to highlight"}

Write the LinkedIn post:"""

        try:
            response = self.model.generate_content(prompt)
            post_content = response.text.strip()

            # Create the post file
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            status = 'approved' if auto_approve else 'pending_review'

            full_content = f"""---
type: linkedin_post
created: {datetime.now().isoformat()}
status: {status}
topic: {topic if topic else 'general'}
---

{post_content}
"""

            filepath = self.pending_folder / f'POST_{timestamp}.md'
            filepath.write_text(full_content, encoding='utf-8')

            print(f"\n✅ LinkedIn post generated: {filepath.name}")
            print(f"📝 Status: {status}")
            print(f"\n--- Post Preview ---")
            print(post_content)
            print("--------------------\n")

            if not auto_approve:
                print(f"⚠️  To approve for posting, change 'status: pending_review' to 'status: approved' in the file.")

            return filepath

        except Exception as e:
            print(f"❌ Error generating post: {e}")
            raise


def main():
    """CLI for generating LinkedIn posts."""
    import sys

    load_dotenv()
    vault_path = os.getenv('VAULT_PATH', '../AI_Employee_Vault')

    generator = LinkedInPostGenerator(vault_path)

    print("""
╔════════════════════════════════════════════════════════════╗
║          LinkedIn Post Generator (AI-Powered)              ║
╚════════════════════════════════════════════════════════════╝
    """)

    # Check for command line arguments
    topic = None
    auto_approve = False

    if len(sys.argv) > 1:
        if '--topic' in sys.argv:
            idx = sys.argv.index('--topic')
            if idx + 1 < len(sys.argv):
                topic = sys.argv[idx + 1]

        if '--approve' in sys.argv or '-y' in sys.argv:
            auto_approve = True

    # Generate post
    try:
        post_file = generator.generate_post(topic=topic, auto_approve=auto_approve)
        print(f"✅ Post saved to: {post_file}")
    except Exception as e:
        print(f"❌ Failed to generate post: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

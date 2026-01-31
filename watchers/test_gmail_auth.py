"""Test Gmail authentication."""

import os
import sys
from pathlib import Path

print("=== Gmail Watcher Authentication Test ===")
print(f"Python: {sys.version}")
print(f"Working directory: {os.getcwd()}")

# Check credentials
creds_path = r'D:\DigitalEmploy\client_secret_303568220196-l0mg3nve9hplhftqv3u0c613n1g9ltnj.apps.googleusercontent.com.json'
print(f"\nCredentials file: {creds_path}")
print(f"Exists: {Path(creds_path).exists()}")

# Try importing packages
print("\n=== Testing Imports ===")
try:
    from google.oauth2.credentials import Credentials
    print("[OK] google.oauth2.credentials")
except Exception as e:
    print(f"[FAIL] google.oauth2.credentials: {e}")
    sys.exit(1)

try:
    from google_auth_oauthlib.flow import InstalledAppFlow
    print("[OK] google_auth_oauthlib.flow")
except Exception as e:
    print(f"[FAIL] google_auth_oauthlib.flow: {e}")
    sys.exit(1)

try:
    from googleapiclient.discovery import build
    print("[OK] googleapiclient.discovery")
except Exception as e:
    print(f"[FAIL] googleapiclient.discovery: {e}")
    sys.exit(1)

# Check for existing token
token_path = Path('token.json')
print(f"\n=== Token Status ===")
print(f"Token file: {token_path}")
print(f"Exists: {token_path.exists()}")

if not token_path.exists():
    print("\n=== Starting OAuth Flow ===")
    print("This will open a browser window for authentication...")

    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    try:
        flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
        creds = flow.run_local_server(port=0)

        # Save token
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

        print("\n✓ Authentication successful!")
        print(f"✓ Token saved to: {token_path}")
    except Exception as e:
        print(f"\n✗ Authentication failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
else:
    print("\n✓ Token already exists - loading...")
    try:
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        print("✓ Token loaded successfully")
    except Exception as e:
        print(f"✗ Failed to load token: {e}")
        sys.exit(1)

# Test Gmail API connection
print("\n=== Testing Gmail API ===")
try:
    service = build('gmail', 'v1', credentials=creds)
    results = service.users().messages().list(userId='me', maxResults=1).execute()
    print(f"✓ Gmail API connection successful!")
    print(f"✓ Can access mailbox")
except Exception as e:
    print(f"✗ Gmail API test failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n=== All Tests Passed! ===")
print("You can now run the Gmail watcher.")

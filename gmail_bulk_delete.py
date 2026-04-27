#!/usr/bin/env python3
"""
Gmail Bulk Delete Script
Authenticates with Gmail API and deletes emails from specified senders in bulk.
Supports Docker containerization with environment variables.
"""

import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Gmail API scope - need full access for batch delete
SCOPES = ['https://mail.google.com/']

# Configuration from environment variables or defaults
CREDENTIALS_PATH = os.environ.get('CREDENTIALS_PATH', '.')
AUTO_CONFIRM = os.environ.get('AUTO_CONFIRM', 'false').lower() == 'true'
EMAILS_FILE = os.environ.get('EMAILS_FILE', 'emails.txt')

def load_emails():
    """Load email addresses from file or environment variable."""
    # First check environment variable
    if os.environ.get('EMAILS_TO_DELETE'):
        emails = os.environ.get('EMAILS_TO_DELETE').split(',')
        return [e.strip() for e in emails if e.strip()]
    
    # Then try to load from file
    emails_file_path = os.path.join(CREDENTIALS_PATH, EMAILS_FILE)
    if not os.path.exists(emails_file_path):
        emails_file_path = EMAILS_FILE
    
    if os.path.exists(emails_file_path):
        with open(emails_file_path, 'r') as f:
            emails = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        return emails
    
    print(f"Warning: No emails file found at {emails_file_path}")
    return []

# Load emails from file or env
EMAILS_TO_DELETE = load_emails()

# Search category (set to empty string to search all emails)
CATEGORY = os.environ.get('CATEGORY', '')


def authenticate_gmail():
    """Authenticate with Gmail API and return the service object."""
    creds = None
    token_path = os.path.join(CREDENTIALS_PATH, 'token.pickle')
    credentials_file = os.path.join(CREDENTIALS_PATH, 'credentials.json')
    
    # Check if token.pickle exists (stored credentials)
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(credentials_file):
                print(f"Error: credentials.json not found at {credentials_file}!")
                print("Please download it from Google Cloud Console:")
                print("1. Go to https://console.cloud.google.com/")
                print("2. Create a project and enable Gmail API")
                print("3. Create OAuth 2.0 credentials (Desktop app)")
                print("4. Download and save as 'credentials.json' in the credentials folder")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file(credentials_file, SCOPES)
            flow.redirect_uri = 'urn:ietf:wg:oauth:2.0:oob'
            
            # Generate auth URL manually for headless/Docker environments
            auth_url, _ = flow.authorization_url(prompt='consent')
            
            print("\n" + "=" * 50)
            print("Open this URL in your browser to authorize:")
            print("=" * 50)
            print(f"\n{auth_url}\n")
            print("=" * 50)
            
            code = input("Enter the authorization code: ").strip()
            flow.fetch_token(code=code)
            creds = flow.credentials
        
        # Save credentials for future use
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('gmail', 'v1', credentials=creds)


def search_emails(service, query, max_results=500):
    """Search for emails matching the query."""
    messages = []
    page_token = None
    
    while True:
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=min(max_results - len(messages), 500),
            pageToken=page_token
        ).execute()
        
        if 'messages' in results:
            messages.extend(results['messages'])
        
        page_token = results.get('nextPageToken')
        if not page_token or len(messages) >= max_results:
            break
    
    return messages


def delete_emails_batch(service, message_ids):
    """Delete emails in batch (move to trash)."""
    if not message_ids:
        return 0
    
    # Gmail API allows batch delete of up to 1000 messages
    batch_size = 1000
    deleted_count = 0
    
    for i in range(0, len(message_ids), batch_size):
        batch = message_ids[i:i + batch_size]
        service.users().messages().batchDelete(
            userId='me',
            body={'ids': batch}
        ).execute()
        deleted_count += len(batch)
        print(f"  Deleted batch: {deleted_count}/{len(message_ids)}")
    
    return deleted_count


def bulk_delete_from_senders(service, email_addresses, category=None):
    """Delete all emails from specified senders."""
    total_deleted = 0
    
    for email in email_addresses:
        # Build search query
        query = f'from:{email}'
        if category:
            query += f' category:{category}'
        
        print(f"\nSearching for emails from: {email}")
        messages = search_emails(service, query)
        
        if not messages:
            print(f"  No emails found from {email}")
            continue
        
        print(f"  Found {len(messages)} emails")
        
        # Extract message IDs
        message_ids = [msg['id'] for msg in messages]
        
        # Delete in batch
        deleted = delete_emails_batch(service, message_ids)
        total_deleted += deleted
        print(f"  Deleted {deleted} emails from {email}")
    
    return total_deleted


def main():
    """Main function to run the bulk delete operation."""
    print("=" * 50)
    print("Gmail Bulk Delete Script")
    print("=" * 50)
    
    # Authenticate
    print("\nAuthenticating with Gmail...")
    service = authenticate_gmail()
    
    if not service:
        print("Authentication failed!")
        return
    
    print("Authentication successful!")
    
    # Show configuration
    print(f"\nEmails to delete from:")
    for email in EMAILS_TO_DELETE:
        print(f"  - {email}")
    print(f"Category filter: {CATEGORY or 'None'}")
    
    # Confirm before deletion
    if AUTO_CONFIRM:
        print("\nAuto-confirm enabled, proceeding with deletion...")
        confirm = 'yes'
    else:
        confirm = input("\nProceed with deletion? (yes/no): ")
    
    if confirm.lower() != 'yes':
        print("Operation cancelled.")
        return
    
    # Perform bulk delete
    total = bulk_delete_from_senders(service, EMAILS_TO_DELETE, CATEGORY)
    
    print("\n" + "=" * 50)
    print(f"Total emails deleted: {total}")
    print("=" * 50)


if __name__ == '__main__':
    main()

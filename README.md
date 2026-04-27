# Gmail Bulk Delete Script

Delete emails from multiple senders in bulk using Gmail API with Docker.

## Prerequisites

- Docker and Docker Compose installed
- Google account

## Setup

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click the project dropdown (top-left) → **New Project**
3. Enter project name: `Gmail Bulk Delete`
4. Click **Create**

### Step 2: Enable Gmail API

1. In your project, go to **APIs & Services** → **Library**
2. Search for `Gmail API`
3. Click on it → Click **Enable**

### Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**
2. Click **Get Started** (or fill the form directly)
3. Fill in:
   - App name: `Gmail Bulk Delete`
   - User support email: your email
   - Developer contact email: your email
4. Click **Next** / **Save and Continue**
5. For Scopes: click **Add or Remove Scopes**
   - Search and select `https://mail.google.com/`
   - Click **Update**
6. Click **Save and Continue**
7. Add Test Users:
   - Click **Add Users**
   - Enter your Gmail address
   - Click **Save**

### Step 4: Create OAuth Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Application type: **Desktop app**
4. Name: `Gmail Bulk Delete Client`
5. Click **Create**
6. Click **Download JSON**
7. Create credentials folder and move the file:
   ```bash
   mkdir -p credentials
   mv ~/Downloads/client_secret_*.json credentials/credentials.json
   ```

### Step 5: Configure Email Addresses

Edit `emails.txt` file with email addresses to delete (one per line):

```
# Add email addresses to delete (one per line)
# Lines starting with # are comments
hello@thrivemarket.com
newsletter@example.com
promotions@company.com
```

## Execution

### Run with Docker Compose

```bash
# Build the container
docker-compose build

# Run the script
docker-compose run --rm gmail-cleaner
```

### First Run Authentication

1. The script will display an authorization URL
2. Copy and open the URL in your browser
3. Sign in with your Google account
4. Click **Continue** (ignore the "unverified app" warning)
5. Grant permissions
6. Copy the authorization code
7. Paste the code back in the terminal

The token is saved in `credentials/token.pickle` for future runs.

### Run with Docker Directly

```bash
# Build
docker build -t gmail-bulk-delete .

# Run
docker run -it --rm \
  -v $(pwd)/credentials:/app/credentials \
  -v $(pwd)/emails.txt:/app/emails.txt \
  gmail-bulk-delete
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `CATEGORY` | Gmail category filter (promotions, social, updates, forums, or empty for all) | empty (all) |
| `AUTO_CONFIRM` | Skip confirmation prompt (true/false) | false |
| `EMAILS_TO_DELETE` | Comma-separated emails (overrides emails.txt) | - |

### Examples

Delete only from Promotions category:
```bash
docker-compose run --rm -e CATEGORY=promotions gmail-cleaner
```

Auto-confirm deletion (no prompt):
```bash
docker-compose run --rm -e AUTO_CONFIRM=true gmail-cleaner
```

## File Structure

```
.
├── credentials/
│   ├── credentials.json    # OAuth credentials (from Google Cloud)
│   └── token.pickle        # Cached auth token (auto-generated)
├── emails.txt              # List of email addresses to delete
├── gmail_bulk_delete.py    # Main script
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Troubleshooting

### "Request had insufficient authentication scopes"
Delete the cached token and re-authenticate:
```bash
rm credentials/token.pickle
docker-compose run --rm gmail-cleaner
```

### "Access denied" or "App not verified"
Make sure you added your Gmail address as a test user in OAuth consent screen.

### No emails found
- Check if the email addresses in `emails.txt` are correct
- Try removing the category filter by setting `CATEGORY=` (empty)
- Verify emails exist in your Gmail account

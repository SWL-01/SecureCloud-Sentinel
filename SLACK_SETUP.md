# Slack API Setup for HITL (Human-in-the-Loop)

This guide explains how to create a Slack Incoming Webhook and configure it for the SecureCloud Sentinel HITL approval system.

---

## Step 1: Create a Slack App

1. Go to **[Slack API Apps](https://api.slack.com/apps)**
2. Click **"Create New App"**
3. Choose **"From scratch"**
4. Enter an **App Name** (e.g. `SecureCloud Sentinel HITL`)
5. Select your **Workspace**
6. Click **"Create App"**

---

## Step 2: Enable Incoming Webhooks

1. In the left sidebar, click **"Incoming Webhooks"**
2. Toggle **"Activate Incoming Webhooks"** to **ON**
3. Scroll down and click **"Add New Webhook to Workspace"**
4. Select the **channel** where approval alerts should appear (e.g. `#security-alerts`)
5. Click **"Allow"**
6. Copy the generated **Webhook URL** (format: `https://hooks.slack.com/services/T.../B.../xxx`)

---

## Step 3: Configure Environment Variables

Create a `.env` file in the project root (or export variables):

```bash
# Required for Slack notifications
export SLACK_WEBHOOK_URL="https://hooks.slack.com/services/YOUR/WEBHOOK/URL"

# Optional: Base URL for approval links in Slack message (default: http://localhost:8001)
export HITL_BASE_URL="http://localhost:8001"
```

**Important:** Never commit your webhook URL to version control. Add `.env` to `.gitignore`.

---

## Step 4: Test the Integration

1. Start the HITL service:
   ```bash
   cd SecureCloud-Sentinel
   pip install -r hitl/requirements.txt
   export SLACK_WEBHOOK_URL="your-webhook-url"
   uvicorn hitl.main:app --host 0.0.0.0 --port 8001
   ```

2. Trigger a high-risk action:
   ```bash
   curl -X POST http://localhost:8001/api/check \
     -H "Content-Type: application/json" \
     -d '{"action": "rm -rf /tmp/sensitive_data"}'
   ```

3. You should receive a Slack notification in your channel with the pending action details.

4. Approve the action:
   ```bash
   curl -X POST http://localhost:8001/api/approve/<action_id>
   ```

---

## Alternative: Slack App with OAuth (Advanced)

If you need to post to multiple channels or use `chat.postMessage`:

1. Go to **OAuth & Permissions** in your Slack app
2. Add Bot Token Scopes: `chat:write`, `chat:write.public`
3. Install the app to your workspace
4. Copy the **Bot User OAuth Token** (starts with `xoxb-`)
5. Use `SLACK_BOT_TOKEN` instead of `SLACK_WEBHOOK_URL` (requires code changes in `slack_client.py`)

---

## Security Notes

- **Keep your webhook URL secret** – anyone with it can post to your Slack channel
- Use a **dedicated channel** (e.g. `#hitl-approvals`) for approval alerts
- Consider **Slack app permissions** for production (review `chat:write` scope)
- For production, use **HTTPS** and restrict `HITL_BASE_URL` to your deployed URL

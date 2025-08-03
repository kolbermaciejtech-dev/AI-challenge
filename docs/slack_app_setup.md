# Slack App Setup Instructions

This document provides step-by-step instructions for setting up the App Analytics Slack Bot in your Slack workspace.

## 1. Create a Slack App

1. Go to [https://api.slack.com/apps](https://api.slack.com/apps) and click "Create New App"
2. Choose "From scratch" and provide the following details:
   - App Name: App Analytics Bot
   - Development Slack Workspace: [Your Workspace]

## 2. Configure Bot Features

### Basic Information

1. Navigate to "Basic Information" in the left sidebar
2. Under "App Credentials", note the "Signing Secret" - you'll need this for your `.env` file

### App-Level Tokens

1. Navigate to "Basic Information" > "App-Level Tokens"
2. Click "Generate Token and Scopes"
3. Name: App Analytics Bot Token
4. Add the scope: `connections:write`
5. Click "Generate"
6. Copy the generated token (starts with `xapp-`) - you'll need this for your `.env` file

### Socket Mode

1. Navigate to "Socket Mode" in the left sidebar
2. Toggle "Enable Socket Mode" to On
3. If prompted, generate an app-level token (as described above)

### OAuth & Permissions

1. Navigate to "OAuth & Permissions" in the left sidebar
2. Under "Bot Token Scopes", add the following scopes:
   - `app_mentions:read`
   - `channels:history`
   - `chat:write`
   - `files:write`
   - `im:history`
   - `im:read`
   - `im:write`
3. Scroll up to "OAuth Tokens for Your Workspace"
4. Click "Install to Workspace"
5. Review the permissions and click "Allow"
6. Copy the "Bot User OAuth Token" (starts with `xoxb-`) - you'll need this for your `.env` file

### Event Subscriptions

1. Navigate to "Event Subscriptions" in the left sidebar
2. Toggle "Enable Events" to On
3. Under "Subscribe to bot events", add the following events:
   - `app_mention`
   - `message.im`
4. Click "Save Changes"

## 3. Install the App to Your Workspace

1. Navigate to "Install App" in the left sidebar
2. Click "Install to Workspace"
3. Review the permissions and click "Allow"

## 4. Configure Environment Variables

Update your `.env` file with the Slack credentials you've collected:

```
SLACK_BOT_TOKEN=xoxb-your-token
SLACK_SIGNING_SECRET=your-signing-secret
SLACK_APP_TOKEN=xapp-your-token
```

## 5. Test the Integration

1. Start the App Analytics Slack Bot application
2. In Slack, send a direct message to your bot or mention it in a channel
3. Try a simple query like "How many apps do we have?"
4. The bot should respond with an answer

## Troubleshooting

If you encounter issues with the Slack integration:

1. Check that all required environment variables are set correctly
2. Verify that the bot has been added to the channel you're messaging in
3. Ensure that all required scopes have been granted
4. Check the application logs for error messages
5. Verify that Socket Mode is enabled and the app is running

## Additional Resources

- [Slack API Documentation](https://api.slack.com/docs)
- [Bolt for Python Documentation](https://slack.dev/bolt-python/concepts)
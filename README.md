# App Analytics Slack Bot

A Slack chatbot for data analytics and business intelligence that can answer questions about the Rounds apps portfolio. The chatbot works with an SQL database, converting user questions into SQL statements, executing them, and providing users with interpreted, formatted data.

## Features

- Natural language processing of data queries
- Automatic SQL generation and execution
- Intelligent response formatting (text or tables based on query complexity)
- CSV export functionality
- SQL statement display
- Off-topic question handling
- LangSmith integration for observability

## Architecture

The application is built with the following technologies:

- **Backend**: FastAPI
- **Database**: SQLite (can be replaced with any SQL database)
- **ORM**: SQLAlchemy
- **LLM Integration**: LangChain with OpenAI
- **Slack Integration**: Slack Bolt SDK
- **Observability**: LangSmith

## Prerequisites

- Python 3.9+
- Slack workspace with admin privileges
- OpenAI API key
- LangSmith API key (optional, for observability)

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/app-analytics-slack-bot.git
cd app-analytics-slack-bot
```

### 2. Create and Configure Environment Variables

Copy the example environment file and update it with your credentials:

```bash
cp .env.example .env
```

Edit the `.env` file with your Slack API credentials, OpenAI API key, and other configuration options.

### 3. Create a Slack App

1. Go to [https://api.slack.com/apps](https://api.slack.com/apps) and click "Create New App"
2. Choose "From scratch" and provide a name and workspace
3. Under "OAuth & Permissions", add the following Bot Token Scopes:
   - `app_mentions:read`
   - `channels:history`
   - `chat:write`
   - `files:write`
   - `im:history`
   - `im:read`
   - `im:write`
4. Install the app to your workspace
5. Copy the Bot User OAuth Token to your `.env` file as `SLACK_BOT_TOKEN`
6. Under "Basic Information", copy the Signing Secret to your `.env` file as `SLACK_SIGNING_SECRET`
7. Enable Socket Mode and generate an app-level token with the `connections:write` scope
8. Copy the App-Level Token to your `.env` file as `SLACK_APP_TOKEN`
9. Under "Event Subscriptions", subscribe to the following bot events:
   - `app_mention`
   - `message.im`

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Generate Sample Data

```bash
python scripts/generate_sample_data.py
```

### 6. Run the Application

```bash
python main.py
```

Alternatively, you can use Docker:

```bash
docker-compose up --build
```

## Usage

Once the bot is running and installed in your Slack workspace, you can interact with it in the following ways:

### Direct Messages

Simply send a message to the bot with your question:

```
How many apps do we have?
```

### Channel Mentions

Mention the bot in a channel followed by your question:

```
@app-analytics-bot which country generates the most revenue?
```

### Special Commands

- To export data as CSV: `export as csv`
- To view the SQL query used: `show me sql`

## Example Queries

- Simple questions:
  - "How many apps do we have?"
  - "How many iOS apps do we have?"
  - "What's the total revenue for TikTok?"

- Complex questions:
  - "Which country generates the most revenue?"
  - "List all iOS apps sorted by their popularity"
  - "Which apps had the biggest change in UA spend comparing Jan 2025 to Dec 2024?"

## Development Roadmap

### CI/CD Pipeline

- GitHub Actions workflow for automated testing and deployment
- Automated Docker image building and pushing to container registry
- Deployment to Kubernetes or serverless platforms

### Security Measures

- User-level access permissions
- Data encryption at rest and in transit
- Rate limiting and request validation
- Audit logging

### Upcoming Features

- Multi-database support
- Data visualization capabilities
- Scheduled reports
- Custom SQL query templates
- User feedback collection
- Conversation memory and context awareness

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
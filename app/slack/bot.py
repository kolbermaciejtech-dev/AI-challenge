import os
import re
import tempfile
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv
from langsmith import trace

from app.llm.sql_chain import SQLChain

# Load environment variables
load_dotenv()

# Initialize the Slack app
app = App(
    token=os.environ.get("SLACK_BOT_TOKEN"),
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET")
)

# Initialize the SQL chain
sql_chain = SQLChain()

# Store conversation context
conversation_context = {}


@app.event("app_mention")
@trace
def handle_app_mentions(body, say):
    """
    Handle mentions of the bot in channels.
    """
    event = body["event"]
    channel_id = event["channel"]
    user_id = event["user"]
    text = event["text"]
    
    # Extract the actual query (remove the bot mention)
    query = re.sub(r'<@[A-Z0-9]+>', '', text).strip()
    
    # Process the query
    _process_message(query, channel_id, user_id, say)


@app.event("message")
@trace
def handle_direct_messages(body, say):
    """
    Handle direct messages to the bot.
    """
    event = body.get("event", {})
    
    # Skip bot messages and messages in channels (not DMs)
    if event.get("bot_id") or event.get("channel_type") != "im":
        return
    
    channel_id = event["channel"]
    user_id = event["user"]
    text = event["text"]
    
    # Process the message
    _process_message(text, channel_id, user_id, say)


@trace
def _process_message(text, channel_id, user_id, say):
    """
    Process a message and generate a response.
    """
    # Check for special commands
    if text.lower() in ["export as csv", "export this as csv", "download csv", "get csv"]:
        _handle_csv_export(channel_id, user_id, say)
        return
    
    if any(phrase in text.lower() for phrase in ["show sql", "show me sql", "show the sql", "what sql", "sql query"]):
        _handle_sql_request(channel_id, user_id, say)
        return
    
    # Process the query with the SQL chain
    result = sql_chain.process_query(text)
    
    # Store the context for this conversation
    conversation_context[f"{channel_id}_{user_id}"] = {
        "last_query": result["query"],
        "last_result": result["result"]
    }
    
    # Send the response
    if result["show_table"] and result["result"] is not None:
        # Format as a table for complex results
        _send_table_response(result, channel_id, say)
    else:
        # Send a simple text response
        say(result["response"])


@trace
def _handle_csv_export(channel_id, user_id, say):
    """
    Handle a request to export data as CSV.
    """
    context_key = f"{channel_id}_{user_id}"
    
    if context_key not in conversation_context or conversation_context[context_key].get("last_result") is None:
        say("I don't have any recent query results to export. Please ask a question first.")
        return
    
    # Get the last result
    result = conversation_context[context_key]["last_result"]
    
    # Create a temporary file with the CSV data
    with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as temp_file:
        result.to_csv(temp_file.name, index=False)
        temp_file_path = temp_file.name
    
    # Upload the file to Slack
    try:
        app.client.files_upload_v2(
            channel=channel_id,
            file=temp_file_path,
            title="Query Results.csv",
            initial_comment="Here's your data export:"
        )
    except Exception as e:
        say(f"I encountered an error while exporting the CSV: {str(e)}")
    finally:
        # Clean up the temporary file
        os.unlink(temp_file_path)


@trace
def _handle_sql_request(channel_id, user_id, say):
    """
    Handle a request to show the SQL query.
    """
    context_key = f"{channel_id}_{user_id}"
    
    if context_key not in conversation_context or conversation_context[context_key].get("last_query") is None:
        say("I don't have any recent SQL queries to show. Please ask a question first.")
        return
    
    # Get the last query
    query = conversation_context[context_key]["last_query"]
    
    # Send the query as a code block
    say(f"Here's the SQL query I used:\n```sql\n{query}\n```")


@trace
def _send_table_response(result, channel_id, say):
    """
    Send a response with a formatted table.
    """
    # Get the DataFrame
    df = result["result"]
    
    if df is None or df.empty:
        say(result["response"])
        return
    
    # Format as a code block for better readability
    table_str = df.to_string(index=False)
    message = f"{result['response']}\n\n```\n{table_str}\n```"
    
    # Add a note about exporting as CSV
    message += "\n\n_You can type 'export as csv' to download this data._"
    
    say(message)


def start_bot():
    """
    Start the Slack bot.
    """
    handler = SocketModeHandler(app, os.environ.get("SLACK_APP_TOKEN"))
    handler.start()
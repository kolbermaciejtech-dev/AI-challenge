import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import pandas as pd

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.slack.bot import _process_message, _handle_csv_export, _handle_sql_request


class TestSlackBot(unittest.TestCase):
    """Test cases for the Slack bot."""
    
    @patch('app.slack.bot.sql_chain')
    def test_process_message_simple(self, mock_sql_chain):
        """Test processing a simple message."""
        # Mock the SQL chain
        mock_sql_chain.process_query.return_value = {
            "response": "There are 15 apps in our portfolio.",
            "query": "SELECT COUNT(DISTINCT app_name) FROM app_metrics",
            "result": None,
            "show_table": False
        }
        
        # Mock the say function
        mock_say = MagicMock()
        
        # Process the message
        _process_message("How many apps do we have?", "C12345", "U12345", mock_say)
        
        # Check that the say function was called with the correct message
        mock_say.assert_called_once_with("There are 15 apps in our portfolio.")
    
    @patch('app.slack.bot.sql_chain')
    def test_process_message_table(self, mock_sql_chain):
        """Test processing a message that returns a table."""
        # Create a mock DataFrame
        df = pd.DataFrame({
            "app_name": ["TikTok", "Instagram", "Facebook"],
            "installs": [1000, 2000, 3000]
        })
        
        # Mock the SQL chain
        mock_sql_chain.process_query.return_value = {
            "response": "Here are the top apps by installs:",
            "query": "SELECT app_name, SUM(installs) as installs FROM app_metrics GROUP BY app_name ORDER BY installs DESC LIMIT 3",
            "result": df,
            "show_table": True
        }
        
        # Mock the say function
        mock_say = MagicMock()
        
        # Process the message
        _process_message("What are the top apps by installs?", "C12345", "U12345", mock_say)
        
        # Check that the say function was called
        mock_say.assert_called_once()
        
        # Get the call arguments
        args, _ = mock_say.call_args
        message = args[0]
        
        # Check that the message contains the response and table
        self.assertIn("Here are the top apps by installs:", message)
        self.assertIn("```", message)
        self.assertIn("TikTok", message)
        self.assertIn("Instagram", message)
        self.assertIn("Facebook", message)
    
    @patch('app.slack.bot.conversation_context')
    @patch('app.slack.bot.app')
    @patch('tempfile.NamedTemporaryFile')
    def test_handle_csv_export(self, mock_temp_file, mock_app, mock_context):
        """Test handling a CSV export request."""
        # Create a mock DataFrame
        df = pd.DataFrame({
            "app_name": ["TikTok", "Instagram"],
            "installs": [1000, 2000]
        })
        
        # Mock the conversation context
        mock_context.get.return_value = {
            "last_query": "SELECT app_name, SUM(installs) as installs FROM app_metrics GROUP BY app_name ORDER BY installs DESC LIMIT 2",
            "last_result": df
        }
        
        # Mock the temporary file
        mock_file = MagicMock()
        mock_temp_file.return_value.__enter__.return_value = mock_file
        mock_file.name = "/tmp/test.csv"
        
        # Mock the say function
        mock_say = MagicMock()
        
        # Handle the CSV export
        _handle_csv_export("C12345", "U12345", mock_say)
        
        # Check that the file was uploaded
        mock_app.client.files_upload_v2.assert_called_once()
    
    @patch('app.slack.bot.conversation_context')
    def test_handle_sql_request(self, mock_context):
        """Test handling an SQL request."""
        # Mock the conversation context
        mock_context.get.return_value = {
            "last_query": "SELECT COUNT(DISTINCT app_name) FROM app_metrics",
            "last_result": None
        }
        
        # Mock the say function
        mock_say = MagicMock()
        
        # Handle the SQL request
        _handle_sql_request("C12345", "U12345", mock_say)
        
        # Check that the say function was called with the correct message
        mock_say.assert_called_once()
        args, _ = mock_say.call_args
        message = args[0]
        
        # Check that the message contains the SQL query
        self.assertIn("Here's the SQL query I used:", message)
        self.assertIn("```sql", message)
        self.assertIn("SELECT COUNT(DISTINCT app_name) FROM app_metrics", message)


if __name__ == "__main__":
    unittest.main()
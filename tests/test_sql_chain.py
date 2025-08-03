import sys
import os
import unittest
from unittest.mock import patch, MagicMock
import pandas as pd

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.llm.sql_chain import SQLChain


class TestSQLChain(unittest.TestCase):
    """Test cases for the SQLChain class."""
    
    @patch('app.llm.sql_chain.ChatOpenAI')
    @patch('app.llm.sql_chain.SQLDatabase')
    def setUp(self, mock_db, mock_llm):
        """Set up the test environment."""
        self.mock_db = mock_db
        self.mock_llm = mock_llm
        self.sql_chain = SQLChain()
    
    @patch('app.llm.sql_chain.SQLChain._is_off_topic')
    @patch('app.llm.sql_chain.engine')
    def test_process_query_simple(self, mock_engine, mock_is_off_topic):
        """Test processing a simple query."""
        # Mock the off-topic check
        mock_is_off_topic.return_value = False
        
        # Mock the SQL chain
        self.sql_chain.sql_chain = MagicMock()
        self.sql_chain.sql_chain.invoke.return_value = "SELECT COUNT(DISTINCT app_name) FROM app_metrics"
        
        # Mock the response chain
        self.sql_chain.response_chain = MagicMock()
        self.sql_chain.response_chain.invoke.return_value = "There are 15 apps in our portfolio."
        
        # Mock the database connection and result
        mock_conn = MagicMock()
        mock_engine.connect.return_value.__enter__.return_value = mock_conn
        
        mock_result = MagicMock()
        mock_conn.execute.return_value = mock_result
        mock_result.keys.return_value = ["count"]
        mock_result.fetchall.return_value = [(15,)]
        
        # Process the query
        result = self.sql_chain.process_query("How many apps do we have?")
        
        # Check the result
        self.assertEqual(result["response"], "There are 15 apps in our portfolio.")
        self.assertEqual(result["query"], "SELECT COUNT(DISTINCT app_name) FROM app_metrics")
        self.assertFalse(result["show_table"])
    
    @patch('app.llm.sql_chain.SQLChain._is_off_topic')
    def test_off_topic_query(self, mock_is_off_topic):
        """Test processing an off-topic query."""
        # Mock the off-topic check
        mock_is_off_topic.return_value = True
        
        # Process the query
        result = self.sql_chain.process_query("What's the weather like today?")
        
        # Check the result
        self.assertIn("I'm designed to help with questions about the app portfolio", result["response"])
        self.assertIsNone(result["query"])
        self.assertIsNone(result["result"])
        self.assertFalse(result["show_table"])
    
    def test_get_last_query(self):
        """Test getting the last executed SQL query."""
        # Set a mock last query
        self.sql_chain.last_query = "SELECT * FROM app_metrics LIMIT 10"
        
        # Get the last query
        query = self.sql_chain.get_last_query()
        
        # Check the result
        self.assertEqual(query, "SELECT * FROM app_metrics LIMIT 10")
    
    def test_get_last_result_csv(self):
        """Test getting the last query result as CSV."""
        # Set a mock last result
        self.sql_chain.last_result = pd.DataFrame({
            "app_name": ["TikTok", "Instagram"],
            "installs": [1000, 2000]
        })
        
        # Get the last result as CSV
        csv = self.sql_chain.get_last_result_csv()
        
        # Check the result
        expected_csv = "app_name,installs\nTikTok,1000\nInstagram,2000\n"
        self.assertEqual(csv, expected_csv)


if __name__ == "__main__":
    unittest.main()
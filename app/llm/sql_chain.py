import os
from typing import Dict, List, Any, Optional
import pandas as pd
from sqlalchemy import text
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.chains import create_sql_query_chain
from langchain_core.output_parsers import StrOutputParser
from langchain.chains.sql_database.prompt import PROMPT, SQL_RESPONSE_PROMPT
from langchain_community.utilities import SQLDatabase
from langchain_core.runnables import RunnablePassthrough
from langsmith import trace
import json

from app.db.models import engine


# Custom SQL generation prompt
SQL_PROMPT = """You are an AI assistant that helps users get insights from a database of mobile app metrics.

The database contains a table called "app_metrics" with the following columns:
- app_name: The name of a mobile app (e.g., TikTok)
- platform: The operating system (iOS or Android)
- date: The specific date for the data being reported
- country: The geographic country where the app metrics were recorded
- installs: The number of times the app was downloaded by users
- in_app_revenue: Revenue generated from purchases made within the app (e.g., premium features, virtual goods, subscriptions)
- ads_revenue: Revenue earned from advertisements displayed within the app
- ua_cost: User Acquisition Cost - the amount spent on marketing and advertising to acquire new app users

Given the following user question, create a SQL query that will answer the user's question.
If the user's question cannot be answered using the database schema, respond with "I cannot answer this question using the available data."

User question: {question}

SQL Query:"""

# Custom response formatting prompt
RESPONSE_PROMPT = """You are a helpful AI assistant for a mobile app analytics company. You help users understand data about their app portfolio.

Based on the SQL query and its results, provide a clear, concise answer to the user's question.
For simple questions with single values or small result sets, provide a plain text response.
For complex questions with larger result sets, format the response as a table and provide a brief explanation.

Always maintain a friendly, professional tone. If you're making assumptions in your analysis (e.g., about time periods), clearly state them.

If the SQL query couldn't be generated or executed, politely explain that you can't answer the question with the available data.

User question: {question}
SQL query: {query}
SQL response: {response}

Your answer:"""


class SQLChain:
    def __init__(self):
        """Initialize the SQL chain with LangChain components."""
        # Initialize the database connection
        self.db = SQLDatabase(engine)
        
        # Initialize the LLM
        self.llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0,
        )
        
        # Create the SQL generation chain
        self.sql_chain = create_sql_query_chain(
            self.llm,
            self.db,
            prompt=ChatPromptTemplate.from_template(SQL_PROMPT)
        )
        
        # Create the response formatting chain
        self.response_prompt = ChatPromptTemplate.from_template(RESPONSE_PROMPT)
        self.response_chain = self.response_prompt | self.llm | StrOutputParser()
        
        # Store the last query and result for export and SQL display
        self.last_query = None
        self.last_result = None
    
    @trace
    def process_query(self, question: str) -> Dict[str, Any]:
        """
        Process a natural language query and return the response.
        
        Args:
            question: The user's question
            
        Returns:
            A dictionary containing the response, query, and whether a table should be displayed
        """
        # Check if the question is off-topic
        if self._is_off_topic(question):
            return {
                "response": "I'm designed to help with questions about the app portfolio analytics. I can't answer questions unrelated to the app data. Please ask me about app installs, revenue, user acquisition costs, or other app metrics.",
                "query": None,
                "result": None,
                "show_table": False
            }
        
        # Generate SQL query
        try:
            query = self.sql_chain.invoke({"question": question})
            self.last_query = query
        except Exception as e:
            return {
                "response": f"I encountered an error while generating the SQL query: {str(e)}",
                "query": None,
                "result": None,
                "show_table": False
            }
        
        # Execute SQL query
        try:
            with engine.connect() as conn:
                result = conn.execute(text(query))
                columns = result.keys()
                rows = result.fetchall()
                
                # Convert to DataFrame for easier manipulation
                df = pd.DataFrame(rows, columns=columns)
                self.last_result = df
                
                # Determine if we should show a table based on result size
                show_table = len(df) > 1 or len(df.columns) > 2
                
                # Format the result for the response chain
                if df.empty:
                    result_str = "No results found."
                else:
                    result_str = df.to_string(index=False)
                
                # Generate the response
                response = self.response_chain.invoke({
                    "question": question,
                    "query": query,
                    "response": result_str
                })
                
                return {
                    "response": response,
                    "query": query,
                    "result": df,
                    "show_table": show_table
                }
        except Exception as e:
            return {
                "response": f"I encountered an error while executing the SQL query: {str(e)}",
                "query": query,
                "result": None,
                "show_table": False
            }
    
    def get_last_query(self) -> Optional[str]:
        """Get the last executed SQL query."""
        return self.last_query
    
    def get_last_result_csv(self) -> Optional[str]:
        """Get the last query result as CSV."""
        if self.last_result is not None:
            return self.last_result.to_csv(index=False)
        return None
    
    @trace
    def _is_off_topic(self, question: str) -> bool:
        """
        Determine if a question is off-topic (not related to app analytics).
        
        Args:
            question: The user's question
            
        Returns:
            True if the question is off-topic, False otherwise
        """
        # Use the LLM to determine if the question is off-topic
        prompt = ChatPromptTemplate.from_template(
            """You are an AI assistant that helps users get insights from a database of mobile app metrics.
            
            The database contains information about:
            - App names
            - Platforms (iOS or Android)
            - Dates
            - Countries
            - Installs
            - In-app revenue
            - Ads revenue
            - User acquisition costs
            
            Determine if the following question is related to this app analytics data or if it's off-topic.
            
            Question: {question}
            
            Respond with "on-topic" if the question is related to the app analytics data, or "off-topic" if it's not.
            """
        )
        
        chain = prompt | self.llm | StrOutputParser()
        result = chain.invoke({"question": question})
        
        return "off-topic" in result.lower()
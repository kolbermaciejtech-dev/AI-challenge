from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import pandas as pd
from io import StringIO

from app.db.models import get_db, AppMetrics
from app.llm.sql_chain import SQLChain

router = APIRouter()
sql_chain = SQLChain()


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "ok"}


@router.get("/query")
async def query(
    question: str,
    db: Session = Depends(get_db)
):
    """
    Process a natural language query and return the response.
    """
    result = sql_chain.process_query(question)
    return result


@router.get("/export-csv")
async def export_csv():
    """
    Export the last query result as CSV.
    """
    csv_data = sql_chain.get_last_result_csv()
    if csv_data is None:
        raise HTTPException(status_code=404, detail="No query results available")
    
    return {"csv_data": csv_data}


@router.get("/last-query")
async def get_last_query():
    """
    Get the last executed SQL query.
    """
    query = sql_chain.get_last_query()
    if query is None:
        raise HTTPException(status_code=404, detail="No query available")
    
    return {"query": query}
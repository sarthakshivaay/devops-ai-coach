"""
Error handling utilities for dashboard pages
Provides safe database query execution with error handling and logging
"""
import streamlit as st
import logging
from functools import wraps
from typing import Any, Callable, Optional

logger = logging.getLogger(__name__)


def safe_db_query(query: str, params: Optional[tuple] = None, error_msg: str = "Failed to fetch data", fallback: Any = None) -> Any:
    """Execute database query with error handling"""
    from utils.db_postgres import db
    
    try:
        if params:
            return db.execute_query(query, params)
        return db.execute_query(query)
    except Exception as e:
        logger.error(f"Query error: {str(e)}")
        st.error(f"⚠️ {error_msg}")
        st.caption(f"Debug: {str(e)}")
        return fallback


def ensure_data(data: Any, error_msg: str = "No data available"):
    """Check if data exists and show error if not"""
    if not data:
        st.warning(f"⚠️ {error_msg}")
        return False
    return True


def handle_db_error(error_msg: str = "An error occurred"):
    """Decorator to handle database errors gracefully"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Error in {func.__name__}: {str(e)}")
                st.error(f"⚠️ {error_msg}")
                return None
        return wrapper
    return decorator

"""
Function definitions and implementations for the AI agent

These functions allow the AI to:
1. Query the database for business intelligence
2. Search online for external market information
3. Get quick summary metrics
"""
import json
import sys
from pathlib import Path
from typing import Dict, Any, List
import requests
from sqlalchemy import text
from datetime import datetime, date

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.db_connection import db_manager
from utils.config import config


# Function definitions for Azure OpenAI function calling
FUNCTION_DEFINITIONS = [
    {
        "name": "query_database",
        "description": "Execute SQL queries to analyze business data. Use this to answer questions about sales, customers, revenue, support tickets, projects, employees, and other business metrics. Can filter by date ranges, regions, products, customers, etc.",
        "parameters": {
            "type": "object",
            "properties": {
                "query_description": {
                    "type": "string",
                    "description": "A clear description of what data you want to retrieve (e.g., 'Get total revenue for Q3 2024', 'List top 5 customers by revenue', 'Count of open support tickets')"
                },
                "sql_query": {
                    "type": "string",
                    "description": "The SQL query to execute. Use standard PostgreSQL syntax. Available tables: customers, employees, products, sales_transactions, projects, support_tickets, marketing_campaigns, invoices, revenue_targets, customer_interactions"
                }
            },
            "required": ["query_description", "sql_query"]
        }
    },
    {
        "name": "search_online",
        "description": "Search the web using Bing Search API to find current market trends, competitor information, industry news, and external business intelligence. Use this when the question requires information not in the database.",
        "parameters": {
            "type": "object",
            "properties": {
                "search_query": {
                    "type": "string",
                    "description": "The search query to find relevant information (e.g., 'cloud computing trends 2024', 'B2B SaaS market growth')"
                }
            },
            "required": ["search_query"]
        }
    },
    {
        "name": "get_summary_metrics",
        "description": "Get a quick overview of key business metrics including total revenue, customer count, active customers, average deal size, support ticket stats, and employee counts.",
        "parameters": {
            "type": "object",
            "properties": {
                "time_period": {
                    "type": "string",
                    "description": "Optional time period filter (e.g., '2024', 'Q3 2024', 'last 30 days', 'YTD'). If not specified, returns all-time metrics.",
                    "enum": ["all_time", "2024", "2023", "Q1 2024", "Q2 2024", "Q3 2024", "Q4 2024", "YTD", "last_30_days", "last_90_days"]
                }
            }
        }
    }
]


def query_database(query_description: str, sql_query: str) -> Dict[str, Any]:
    """
    Execute a SQL query against the business intelligence database

    Args:
        query_description: Description of what the query does
        sql_query: The SQL query to execute

    Returns:
        Dictionary with query results
    """
    try:
        with db_manager.get_session() as session:
            result = session.execute(text(sql_query))

            # Convert results to list of dictionaries
            columns = result.keys()
            rows = []
            for row in result.fetchall():
                row_dict = {}
                for i, col in enumerate(columns):
                    value = row[i]
                    # Convert date/datetime objects to strings
                    if isinstance(value, (date, datetime)):
                        value = value.isoformat()
                    # Convert Decimal to float for JSON serialization
                    elif hasattr(value, '__float__'):
                        value = float(value)
                    row_dict[col] = value
                rows.append(row_dict)

            return {
                "success": True,
                "query_description": query_description,
                "row_count": len(rows),
                "data": rows[:100],  # Limit to 100 rows for display
                "truncated": len(rows) > 100
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "query_description": query_description
        }


def search_online(search_query: str) -> Dict[str, Any]:
    """
    Search the web using Bing Search API

    Args:
        search_query: The search query

    Returns:
        Dictionary with search results
    """
    # Check if Bing API key is configured
    if not config.BING_SEARCH_API_KEY:
        return {
            "success": False,
            "error": "Bing Search API key not configured. Please set BING_SEARCH_API_KEY in your .env file.",
            "message": "Note: This is an optional feature. The demo works without it."
        }

    try:
        # Bing Search API endpoint
        search_url = "https://api.bing.microsoft.com/v7.0/search"

        headers = {"Ocp-Apim-Subscription-Key": config.BING_SEARCH_API_KEY}
        params = {
            "q": search_query,
            "textDecorations": False,
            "textFormat": "HTML",
            "count": 5
        }

        response = requests.get(search_url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        search_results = response.json()

        # Extract relevant information
        results = []
        if "webPages" in search_results and "value" in search_results["webPages"]:
            for result in search_results["webPages"]["value"][:5]:
                results.append({
                    "title": result.get("name", ""),
                    "url": result.get("url", ""),
                    "snippet": result.get("snippet", "")
                })

        return {
            "success": True,
            "search_query": search_query,
            "result_count": len(results),
            "results": results
        }

    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"Search API error: {str(e)}",
            "search_query": search_query
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "search_query": search_query
        }


def get_summary_metrics(time_period: str = "all_time") -> Dict[str, Any]:
    """
    Get summary business metrics

    Args:
        time_period: Time period filter

    Returns:
        Dictionary with summary metrics
    """
    try:
        # Build date filter based on time period
        date_filter = ""
        if time_period == "2024":
            date_filter = "AND transaction_date >= '2024-01-01' AND transaction_date < '2025-01-01'"
        elif time_period == "2023":
            date_filter = "AND transaction_date >= '2023-01-01' AND transaction_date < '2024-01-01'"
        elif time_period == "Q1 2024":
            date_filter = "AND transaction_date >= '2024-01-01' AND transaction_date < '2024-04-01'"
        elif time_period == "Q2 2024":
            date_filter = "AND transaction_date >= '2024-04-01' AND transaction_date < '2024-07-01'"
        elif time_period == "Q3 2024":
            date_filter = "AND transaction_date >= '2024-07-01' AND transaction_date < '2024-10-01'"
        elif time_period == "Q4 2024":
            date_filter = "AND transaction_date >= '2024-10-01' AND transaction_date < '2025-01-01'"

        with db_manager.get_session() as session:
            # Revenue metrics
            revenue_query = f"""
                SELECT
                    SUM(total_amount) as total_revenue,
                    AVG(total_amount) as avg_deal_size,
                    COUNT(*) as transaction_count,
                    COUNT(DISTINCT customer_id) as unique_customers
                FROM sales_transactions
                WHERE deal_stage = 'Closed Won'
                {date_filter}
            """
            revenue_result = session.execute(text(revenue_query)).fetchone()

            # Customer metrics
            customer_query = """
                SELECT
                    COUNT(*) as total_customers,
                    SUM(CASE WHEN account_status = 'Active' THEN 1 ELSE 0 END) as active_customers,
                    SUM(CASE WHEN account_status = 'At Risk' THEN 1 ELSE 0 END) as at_risk_customers,
                    SUM(CASE WHEN account_status = 'Churned' THEN 1 ELSE 0 END) as churned_customers
                FROM customers
            """
            customer_result = session.execute(text(customer_query)).fetchone()

            # Support metrics
            support_query = """
                SELECT
                    COUNT(*) as total_tickets,
                    SUM(CASE WHEN status IN ('Open', 'In Progress') THEN 1 ELSE 0 END) as open_tickets,
                    SUM(CASE WHEN priority = 'Critical' THEN 1 ELSE 0 END) as critical_tickets,
                    AVG(customer_satisfaction) as avg_satisfaction
                FROM support_tickets
            """
            support_result = session.execute(text(support_query)).fetchone()

            # Employee metrics
            employee_query = """
                SELECT
                    COUNT(*) as total_employees,
                    SUM(CASE WHEN employment_status = 'Active' THEN 1 ELSE 0 END) as active_employees
                FROM employees
            """
            employee_result = session.execute(text(employee_query)).fetchone()

            return {
                "success": True,
                "time_period": time_period,
                "metrics": {
                    "revenue": {
                        "total_revenue": float(revenue_result[0]) if revenue_result[0] else 0,
                        "avg_deal_size": float(revenue_result[1]) if revenue_result[1] else 0,
                        "transaction_count": revenue_result[2] or 0,
                        "unique_customers": revenue_result[3] or 0
                    },
                    "customers": {
                        "total": customer_result[0] or 0,
                        "active": customer_result[1] or 0,
                        "at_risk": customer_result[2] or 0,
                        "churned": customer_result[3] or 0
                    },
                    "support": {
                        "total_tickets": support_result[0] or 0,
                        "open_tickets": support_result[1] or 0,
                        "critical_tickets": support_result[2] or 0,
                        "avg_satisfaction": float(support_result[3]) if support_result[3] else 0
                    },
                    "employees": {
                        "total": employee_result[0] or 0,
                        "active": employee_result[1] or 0
                    }
                }
            }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# Function router for easier execution
FUNCTION_MAP = {
    "query_database": query_database,
    "search_online": search_online,
    "get_summary_metrics": get_summary_metrics
}


def execute_function(function_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a function by name with given arguments

    Args:
        function_name: Name of the function to execute
        arguments: Dictionary of function arguments

    Returns:
        Function result
    """
    if function_name not in FUNCTION_MAP:
        return {
            "success": False,
            "error": f"Unknown function: {function_name}"
        }

    try:
        func = FUNCTION_MAP[function_name]
        result = func(**arguments)
        return result
    except Exception as e:
        return {
            "success": False,
            "error": f"Error executing {function_name}: {str(e)}"
        }

"""
Dashboard components with interactive visualizations

Displays:
- Revenue trends over time
- Top customers and products
- Regional performance
- Key metrics cards
- Support and project statistics
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.db_connection import db_manager
from sqlalchemy import text


def load_revenue_trends():
    """Load monthly revenue trends"""
    query = """
        SELECT
            DATE_TRUNC('month', transaction_date) as month,
            SUM(total_amount) as revenue,
            COUNT(*) as transaction_count,
            COUNT(DISTINCT customer_id) as unique_customers
        FROM sales_transactions
        WHERE deal_stage = 'Closed Won'
        GROUP BY DATE_TRUNC('month', transaction_date)
        ORDER BY month
    """

    with db_manager.get_session() as session:
        result = session.execute(text(query))
        df = pd.DataFrame(result.fetchall(), columns=result.keys())

    return df


def load_top_customers(limit=10):
    """Load top customers by revenue"""
    query = f"""
        SELECT
            c.company_name,
            c.industry,
            c.region,
            c.account_status,
            SUM(s.total_amount) as total_revenue,
            COUNT(s.transaction_id) as transaction_count
        FROM customers c
        LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id
        WHERE s.deal_stage = 'Closed Won'
        GROUP BY c.customer_id, c.company_name, c.industry, c.region, c.account_status
        ORDER BY total_revenue DESC
        LIMIT {limit}
    """

    with db_manager.get_session() as session:
        result = session.execute(text(query))
        df = pd.DataFrame(result.fetchall(), columns=result.keys())

    return df


def load_regional_performance():
    """Load revenue by region"""
    query = """
        SELECT
            c.region,
            SUM(s.total_amount) as revenue,
            COUNT(DISTINCT c.customer_id) as customer_count,
            COUNT(s.transaction_id) as transaction_count
        FROM customers c
        LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id
        WHERE s.deal_stage = 'Closed Won'
        GROUP BY c.region
        ORDER BY revenue DESC
    """

    with db_manager.get_session() as session:
        result = session.execute(text(query))
        df = pd.DataFrame(result.fetchall(), columns=result.keys())

    return df


def load_product_performance():
    """Load revenue by product category"""
    query = """
        SELECT
            p.product_category,
            SUM(s.total_amount) as revenue,
            COUNT(s.transaction_id) as transaction_count,
            AVG(s.total_amount) as avg_deal_size
        FROM products p
        LEFT JOIN sales_transactions s ON p.product_id = s.product_id
        WHERE s.deal_stage = 'Closed Won'
        GROUP BY p.product_category
        ORDER BY revenue DESC
    """

    with db_manager.get_session() as session:
        result = session.execute(text(query))
        df = pd.DataFrame(result.fetchall(), columns=result.keys())

    return df


def load_summary_metrics():
    """Load key summary metrics"""
    query = """
        SELECT
            (SELECT SUM(total_amount) FROM sales_transactions WHERE deal_stage = 'Closed Won') as total_revenue,
            (SELECT COUNT(*) FROM customers WHERE account_status = 'Active') as active_customers,
            (SELECT COUNT(*) FROM support_tickets WHERE status IN ('Open', 'In Progress')) as open_tickets,
            (SELECT COUNT(*) FROM projects WHERE project_status = 'In Progress') as active_projects,
            (SELECT AVG(total_amount) FROM sales_transactions WHERE deal_stage = 'Closed Won') as avg_deal_size,
            (SELECT COUNT(DISTINCT customer_id) FROM sales_transactions WHERE deal_stage = 'Closed Won'
             AND transaction_date >= CURRENT_DATE - INTERVAL '30 days') as customers_last_30_days
    """

    with db_manager.get_session() as session:
        result = session.execute(text(query))
        row = result.fetchone()

    return {
        "total_revenue": float(row[0]) if row[0] else 0,
        "active_customers": int(row[1]) if row[1] else 0,
        "open_tickets": int(row[2]) if row[2] else 0,
        "active_projects": int(row[3]) if row[3] else 0,
        "avg_deal_size": float(row[4]) if row[4] else 0,
        "customers_last_30_days": int(row[5]) if row[5] else 0
    }


def render_metric_cards():
    """Render key metrics at the top of dashboard"""
    try:
        metrics = load_summary_metrics()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                label="💰 Total Revenue",
                value=f"${metrics['total_revenue']:,.0f}",
                delta=None
            )

        with col2:
            st.metric(
                label="👥 Active Customers",
                value=f"{metrics['active_customers']}",
                delta=f"{metrics['customers_last_30_days']} last 30 days"
            )

        with col3:
            st.metric(
                label="🎯 Avg Deal Size",
                value=f"${metrics['avg_deal_size']:,.0f}",
                delta=None
            )

        with col4:
            st.metric(
                label="🎫 Open Tickets",
                value=f"{metrics['open_tickets']}",
                delta=f"{metrics['active_projects']} active projects"
            )

    except Exception as e:
        st.error(f"Error loading metrics: {str(e)}")


def render_revenue_chart():
    """Render revenue trends line chart"""
    try:
        df = load_revenue_trends()

        if df.empty:
            st.info("No revenue data available")
            return

        # Create line chart
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df['month'],
            y=df['revenue'],
            mode='lines+markers',
            name='Revenue',
            line=dict(color='#1f77b4', width=3),
            marker=dict(size=8),
            hovertemplate='<b>%{x|%B %Y}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
        ))

        fig.update_layout(
            title="Monthly Revenue Trend",
            xaxis_title="Month",
            yaxis_title="Revenue ($)",
            hovermode='x unified',
            height=400,
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading revenue chart: {str(e)}")


def render_top_customers():
    """Render top customers bar chart"""
    try:
        df = load_top_customers(10)

        if df.empty:
            st.info("No customer data available")
            return

        fig = px.bar(
            df,
            x='total_revenue',
            y='company_name',
            orientation='h',
            title="Top 10 Customers by Revenue",
            labels={'total_revenue': 'Revenue ($)', 'company_name': 'Customer'},
            color='industry',
            hover_data=['region', 'transaction_count']
        )

        fig.update_layout(
            height=500,
            showlegend=True,
            yaxis={'categoryorder': 'total ascending'}
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading top customers: {str(e)}")


def render_regional_performance():
    """Render regional performance chart"""
    try:
        df = load_regional_performance()

        if df.empty:
            st.info("No regional data available")
            return

        col1, col2 = st.columns(2)

        with col1:
            # Revenue by region pie chart
            fig = px.pie(
                df,
                values='revenue',
                names='region',
                title="Revenue by Region",
                hole=0.4
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Customers by region bar chart
            fig = px.bar(
                df,
                x='region',
                y='customer_count',
                title="Customers by Region",
                labels={'customer_count': 'Number of Customers', 'region': 'Region'},
                color='revenue',
                color_continuous_scale='blues'
            )
            st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading regional performance: {str(e)}")


def render_product_mix():
    """Render product category performance"""
    try:
        df = load_product_performance()

        if df.empty:
            st.info("No product data available")
            return

        # Revenue by product category
        fig = px.bar(
            df,
            x='product_category',
            y='revenue',
            title="Revenue by Product Category",
            labels={'revenue': 'Revenue ($)', 'product_category': 'Product Category'},
            color='revenue',
            color_continuous_scale='viridis',
            text='revenue'
        )

        fig.update_traces(texttemplate='$%{text:,.0f}', textposition='outside')
        fig.update_layout(height=400)

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"Error loading product mix: {str(e)}")


def render_dashboard():
    """Render the complete dashboard"""
    st.title("📊 Business Intelligence Dashboard")
    st.markdown("---")

    # Key metrics
    render_metric_cards()

    st.markdown("---")

    # Revenue trends
    render_revenue_chart()

    st.markdown("---")

    # Two column layout
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏆 Top Customers")
        render_top_customers()

    with col2:
        st.subheader("📦 Product Performance")
        render_product_mix()

    st.markdown("---")

    # Regional performance
    st.subheader("🌍 Regional Performance")
    render_regional_performance()


if __name__ == "__main__":
    """Test the dashboard components"""
    st.set_page_config(page_title="BI Dashboard", layout="wide")
    render_dashboard()

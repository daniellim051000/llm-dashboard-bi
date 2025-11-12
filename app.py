"""
AI Business Intelligence Demo - Main Application

A Streamlit application that combines:
- Interactive dashboard with business metrics
- AI-powered chat assistant with Azure OpenAI
- Database insights and analytics
"""
import streamlit as st
import sys
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from utils.config import config
from utils.db_connection import db_manager
from components.dashboard import render_dashboard
from components.chat import render_chat_interface


def initialize_app():
    """Initialize the application"""
    # Set page config
    st.set_page_config(
        page_title=config.APP_TITLE,
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Custom CSS for better styling
    st.markdown("""
        <style>
        .main {
            padding-top: 2rem;
        }
        .stMetric {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
        }
        .stButton>button {
            width: 100%;
        }
        </style>
    """, unsafe_allow_html=True)

    # Initialize database connection (if not already done)
    if "db_initialized" not in st.session_state:
        try:
            db_manager.initialize()
            st.session_state.db_initialized = True
        except Exception as e:
            st.error(f"Failed to connect to database: {str(e)}")
            st.info("Please ensure PostgreSQL is running and configured correctly in your .env file")
            st.stop()


def render_sidebar():
    """Render the sidebar with navigation and info"""
    with st.sidebar:
        st.title("🤖 AI Business Intelligence")

        st.markdown("---")

        # Navigation
        page = st.radio(
            "Navigation",
            ["📊 Dashboard", "💬 AI Chat", "ℹ️ About"],
            label_visibility="collapsed"
        )

        st.markdown("---")

        # Quick stats
        st.markdown("### 📊 Quick Stats")

        try:
            counts = db_manager.get_table_counts()
            if counts:
                st.metric("Customers", counts.get('customers', 0))
                st.metric("Transactions", counts.get('sales_transactions', 0))
                st.metric("Support Tickets", counts.get('support_tickets', 0))
        except:
            st.info("Database statistics unavailable")

        st.markdown("---")

        # Configuration status
        st.markdown("### ⚙️ Configuration")

        # Azure OpenAI status
        if config.AZURE_OPENAI_API_KEY:
            st.success("✓ Azure OpenAI Connected")
        else:
            st.error("✗ Azure OpenAI Not Configured")

        # Database status
        if st.session_state.get("db_initialized"):
            st.success("✓ Database Connected")
        else:
            st.warning("⚠ Database Not Connected")

        # Bing Search status (optional)
        if config.BING_SEARCH_API_KEY:
            st.success("✓ Bing Search Available")
        else:
            st.info("ℹ Bing Search Not Configured (Optional)")

        return page


def render_about_page():
    """Render the about page"""
    st.title("ℹ️ About This Demo")

    st.markdown("""
    ## AI Business Intelligence Demo

    This demo showcases an AI-powered business intelligence system that combines:

    ### 🎯 Key Features

    1. **Interactive Dashboard**
       - Real-time business metrics and KPIs
       - Revenue trends and visualizations
       - Customer and product analytics
       - Regional performance insights

    2. **AI Chat Assistant**
       - Natural language queries
       - Powered by Azure OpenAI (GPT-4)
       - Function calling for database queries
       - Online search integration for market insights

    3. **Intelligent Analysis**
       - Time period comparisons
       - Customer risk identification
       - Performance trends
       - Data-driven recommendations

    ### 🛠️ Technology Stack

    - **Frontend**: Streamlit
    - **Database**: PostgreSQL
    - **AI**: Azure OpenAI (GPT-4) with function calling
    - **Visualization**: Plotly
    - **ORM**: SQLAlchemy

    ### 📊 Data

    The demo uses synthetic data representing a B2B software company with:
    - 100+ customers across multiple regions
    - 1000+ sales transactions over 24 months
    - Support tickets, projects, and campaigns
    - Employee and interaction records

    ### 🚀 Getting Started

    1. Navigate to **📊 Dashboard** to explore business metrics
    2. Go to **💬 AI Chat** to ask questions about your data
    3. Try the demo questions or ask your own!

    ### 💡 Example Questions

    - "How did Q3 2024 sales compare to Q3 2023?"
    - "Show me customers at risk based on support tickets"
    - "What's the revenue breakdown by region?"
    - "What are current trends in cloud computing?"

    ### 📝 Note

    This is a demonstration application with mock data. All customer names,
    companies, and data points are randomly generated.
    """)

    st.markdown("---")

    st.markdown("### 🔧 Configuration")

    with st.expander("View Current Configuration"):
        config.print_config()

    st.markdown("---")

    st.markdown("""
    ### 📚 Resources

    - [Streamlit Documentation](https://docs.streamlit.io)
    - [Azure OpenAI Service](https://azure.microsoft.com/en-us/products/ai-services/openai-service)
    - [PostgreSQL Documentation](https://www.postgresql.org/docs/)
    """)


def main():
    """Main application entry point"""
    # Initialize
    initialize_app()

    # Render sidebar and get selected page
    page = render_sidebar()

    # Render selected page
    if page == "📊 Dashboard":
        render_dashboard()
    elif page == "💬 AI Chat":
        render_chat_interface()
    elif page == "ℹ️ About":
        render_about_page()


if __name__ == "__main__":
    main()

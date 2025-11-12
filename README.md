# AI Business Intelligence Demo

An AI-powered business intelligence dashboard that allows executives to query business data using natural language, powered by Azure OpenAI and Streamlit.

## Features

- **Interactive Dashboard**: Real-time visualizations of sales, customers, projects, and support metrics
- **AI Chat Assistant**: Ask questions in natural language and get intelligent insights
- **Time Comparisons**: Compare metrics across different time periods automatically
- **Online Search Integration**: Enrich answers with external market data via Bing Search
- **Function Calling**: Azure OpenAI agent can execute database queries and search functions

## Quick Start

### Prerequisites

- Python 3.9+
- Docker and Docker Compose
- Azure OpenAI API access

### Installation

1. Clone the repository and navigate to the project directory

2. Create a `.env` file from the example:
```bash
cp .env.example .env
```

3. Edit `.env` and add your Azure OpenAI credentials

4. Install Python dependencies:
```bash
pip install -r requirements.txt
```

5. Start the PostgreSQL database:
```bash
docker-compose up -d
```

6. Generate mock data:
```bash
python database/seed_data.py
```

7. Run the Streamlit app:
```bash
streamlit run app.py
```

8. Open your browser to `http://localhost:8501`

## Project Structure

```
ai-marketing-demo/
├── app.py                    # Main Streamlit application
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # PostgreSQL orchestration
├── database/
│   ├── schema.sql           # Database schema
│   ├── seed_data.py         # Mock data generator
│   └── queries.py           # SQL query functions
├── agents/
│   ├── ai_agent.py          # Azure OpenAI integration
│   ├── functions.py         # Agent function definitions
│   └── prompts.py           # System prompts
├── components/
│   ├── dashboard.py         # Dashboard visualizations
│   └── chat.py              # Chat interface
└── utils/
    ├── db_connection.py     # Database utilities
    └── config.py            # Configuration
```

## Demo Scenarios

Try asking the AI assistant:
- "How did Q3 2024 sales compare to Q3 2023?"
- "Show me our top 5 customers by revenue"
- "What are the current trends in cloud computing?"
- "Which customers are at risk of churning?"

## Technology Stack

- **Frontend**: Streamlit
- **Database**: PostgreSQL
- **AI**: Azure OpenAI (GPT-4) with function calling
- **Search**: Bing Search API
- **Visualization**: Plotly

## License

MIT

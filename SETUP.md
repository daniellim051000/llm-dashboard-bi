# AI Business Intelligence Demo - Setup Guide

## Prerequisites

- Python 3.9 or higher
- Docker and Docker Compose
- Azure OpenAI API access (with GPT-4 deployment)
- (Optional) Bing Search API key

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your credentials
# Required:
#   - AZURE_OPENAI_API_KEY
#   - AZURE_OPENAI_ENDPOINT
#   - AZURE_OPENAI_DEPLOYMENT_NAME
# Optional:
#   - BING_SEARCH_API_KEY (for online search feature)
```

### 3. Start PostgreSQL Database

```bash
# Start PostgreSQL container
docker-compose up -d

# Wait for database to be ready (about 10 seconds)
docker-compose ps
```

### 4. Generate Mock Data

```bash
# This will create tables and populate with realistic data
python database/seed_data.py
```

Expected output:
```
Generating 50 employees...
✓ Created 50 employees
Generating 100 customers...
✓ Created 100 customers
...
✓ Mock data generation successful!
```

### 5. Launch the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## Troubleshooting

### Database Connection Issues

If you see "Failed to connect to database":

1. Check if PostgreSQL is running:
   ```bash
   docker-compose ps
   ```

2. Check database logs:
   ```bash
   docker-compose logs postgres
   ```

3. Verify your .env database settings match docker-compose.yml

### Azure OpenAI Issues

If you see "Azure OpenAI Not Configured":

1. Verify your .env file has:
   - AZURE_OPENAI_API_KEY (your API key)
   - AZURE_OPENAI_ENDPOINT (your resource endpoint)
   - AZURE_OPENAI_DEPLOYMENT_NAME (your deployment name, usually 'gpt-4')

2. Test the connection:
   ```bash
   python agents/ai_agent.py
   ```

### Package Installation Issues

If you encounter errors during `pip install`:

```bash
# Create a virtual environment first
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Then install
pip install -r requirements.txt
```

## Demo Flow

### Exploring the Dashboard

1. Navigate to **📊 Dashboard**
2. View key metrics cards at the top
3. Explore revenue trends, top customers, and regional performance
4. Use the visualizations to understand business performance

### Using the AI Chat

1. Navigate to **💬 AI Chat**
2. Try one of the pre-loaded demo questions in the sidebar
3. Or ask your own questions like:
   - "How did Q3 2024 sales compare to Q3 2023?"
   - "Which customers are at risk?"
   - "Show me our top performing products"
   - "What are the current trends in cloud computing?"

### Understanding Function Calling

When you ask questions, watch for:
- **Function Call Indicators**: The AI will show when it's querying the database or searching online
- **Result Details**: Click the expander to see the actual SQL queries and results
- **Streaming Responses**: The AI streams its analysis in real-time

## Advanced Configuration

### Customizing Mock Data

Edit `database/seed_data.py` to adjust:
- Number of customers, employees, transactions
- Date ranges for data generation
- Business patterns (growth rates, regional distribution)

### Modifying Database Schema

1. Edit `database/models.py` to change table structures
2. Drop existing tables:
   ```bash
   python -c "from utils.db_connection import db_manager; db_manager.initialize(); db_manager.drop_tables()"
   ```
3. Regenerate data:
   ```bash
   python database/seed_data.py
   ```

### Customizing AI Behavior

Edit `agents/prompts.py` to modify:
- System prompt and AI persona
- Communication style
- Analysis guidelines

## Deployment

### Docker Deployment

To deploy the entire application with Docker:

```bash
# Build application image (you'll need to create a Dockerfile)
docker build -t ai-bi-demo .

# Run with docker-compose
docker-compose up
```

### Cloud Deployment

For Azure/AWS/GCP deployment:
1. Ensure PostgreSQL is accessible from the cloud
2. Set environment variables in the cloud platform
3. Deploy Streamlit app using platform-specific methods

## Data Reset

To start fresh with new data:

```bash
# Stop the application
# Drop and recreate database
docker-compose down -v
docker-compose up -d

# Wait 10 seconds, then regenerate data
python database/seed_data.py

# Restart the application
streamlit run app.py
```

## Need Help?

- Check the **ℹ️ About** page in the application
- Review the README.md for project overview
- Check application logs for error details

## Next Steps

1. Customize the demo data for your specific use case
2. Add more demo questions relevant to your audience
3. Extend the dashboard with additional visualizations
4. Add more agent functions for specific analyses
5. Integrate with real data sources

Enjoy your AI Business Intelligence Demo!

"""
Configuration management for the AI Business Intelligence Demo
"""
import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)


class Config:
    """Application configuration"""

    # Azure OpenAI Configuration
    AZURE_OPENAI_API_KEY = os.getenv('AZURE_OPENAI_API_KEY')
    AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')
    AZURE_OPENAI_DEPLOYMENT_NAME = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'gpt-4')
    AZURE_OPENAI_API_VERSION = os.getenv('AZURE_OPENAI_API_VERSION', '2024-02-15-preview')

    # Bing Search API (optional)
    BING_SEARCH_API_KEY = os.getenv('BING_SEARCH_API_KEY')

    # Database Configuration
    POSTGRES_USER = os.getenv('POSTGRES_USER', 'demo_user')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD', 'demo_password')
    POSTGRES_DB = os.getenv('POSTGRES_DB', 'business_intelligence')
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = os.getenv('POSTGRES_PORT', '5432')

    # Application Settings
    APP_TITLE = os.getenv('APP_TITLE', 'AI Business Intelligence Demo')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

    @classmethod
    def get_database_url(cls) -> str:
        """Get PostgreSQL connection URL"""
        return f"postgresql://{cls.POSTGRES_USER}:{cls.POSTGRES_PASSWORD}@{cls.POSTGRES_HOST}:{cls.POSTGRES_PORT}/{cls.POSTGRES_DB}"

    @classmethod
    def validate(cls) -> bool:
        """Validate that required configuration is present"""
        required_vars = [
            ('AZURE_OPENAI_API_KEY', cls.AZURE_OPENAI_API_KEY),
            ('AZURE_OPENAI_ENDPOINT', cls.AZURE_OPENAI_ENDPOINT),
        ]

        missing_vars = [var_name for var_name, var_value in required_vars if not var_value]

        if missing_vars:
            print(f"⚠️  Warning: Missing required environment variables: {', '.join(missing_vars)}")
            print("Please set them in your .env file")
            return False

        return True

    @classmethod
    def print_config(cls):
        """Print current configuration (excluding sensitive data)"""
        print("\n" + "="*50)
        print("Configuration Summary")
        print("="*50)
        print(f"App Title: {cls.APP_TITLE}")
        print(f"Debug Mode: {cls.DEBUG}")
        print(f"\nDatabase:")
        print(f"  Host: {cls.POSTGRES_HOST}:{cls.POSTGRES_PORT}")
        print(f"  Database: {cls.POSTGRES_DB}")
        print(f"  User: {cls.POSTGRES_USER}")
        print(f"\nAzure OpenAI:")
        print(f"  Endpoint: {cls.AZURE_OPENAI_ENDPOINT}")
        print(f"  Deployment: {cls.AZURE_OPENAI_DEPLOYMENT_NAME}")
        print(f"  API Version: {cls.AZURE_OPENAI_API_VERSION}")
        print(f"  API Key: {'✓ Set' if cls.AZURE_OPENAI_API_KEY else '✗ Missing'}")
        print(f"\nBing Search:")
        print(f"  API Key: {'✓ Set' if cls.BING_SEARCH_API_KEY else '✗ Not configured (optional)'}")
        print("="*50 + "\n")


# Create a singleton config instance
config = Config()

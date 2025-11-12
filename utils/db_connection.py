"""
Database connection utilities using SQLAlchemy
"""
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
import sys
from pathlib import Path

# Add parent directory to path to import config and models
sys.path.append(str(Path(__file__).parent.parent))

from utils.config import config
from database.models import Base


class DatabaseManager:
    """Manages database connections and sessions"""

    def __init__(self, database_url: str = None):
        """
        Initialize database manager

        Args:
            database_url: PostgreSQL connection URL (if None, uses config)
        """
        self.database_url = database_url or config.get_database_url()
        self.engine = None
        self.SessionLocal = None

    def initialize(self):
        """Initialize database engine and session factory"""
        try:
            # Create engine with connection pooling
            self.engine = create_engine(
                self.database_url,
                pool_size=10,
                max_overflow=20,
                pool_pre_ping=True,  # Verify connections before using
                echo=config.DEBUG  # Log SQL queries in debug mode
            )

            # Create session factory
            self.SessionLocal = sessionmaker(
                autocommit=False,
                autoflush=False,
                bind=self.engine
            )

            print(f"✓ Database engine initialized: {self.database_url.split('@')[1]}")
            return True

        except Exception as e:
            print(f"✗ Failed to initialize database: {e}")
            return False

    def create_tables(self):
        """Create all tables defined in the ORM models"""
        try:
            Base.metadata.create_all(bind=self.engine)
            print("✓ All database tables created successfully")
            return True
        except Exception as e:
            print(f"✗ Failed to create tables: {e}")
            return False

    def drop_tables(self):
        """Drop all tables (use with caution!)"""
        try:
            Base.metadata.drop_all(bind=self.engine)
            print("✓ All database tables dropped")
            return True
        except Exception as e:
            print(f"✗ Failed to drop tables: {e}")
            return False

    def test_connection(self) -> bool:
        """Test database connection"""
        try:
            with self.engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                result.fetchone()
            print("✓ Database connection test successful")
            return True
        except Exception as e:
            print(f"✗ Database connection test failed: {e}")
            return False

    @contextmanager
    def get_session(self) -> Session:
        """
        Context manager for database sessions

        Usage:
            with db_manager.get_session() as session:
                customers = session.query(Customer).all()
        """
        session = self.SessionLocal()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_table_counts(self) -> dict:
        """Get row counts for all tables"""
        counts = {}
        try:
            with self.get_session() as session:
                from database.models import (
                    Employee, Customer, Product, SalesTransaction,
                    Project, MarketingCampaign, SupportTicket, Invoice,
                    RevenueTarget, CustomerInteraction
                )

                counts = {
                    'employees': session.query(Employee).count(),
                    'customers': session.query(Customer).count(),
                    'products': session.query(Product).count(),
                    'sales_transactions': session.query(SalesTransaction).count(),
                    'projects': session.query(Project).count(),
                    'marketing_campaigns': session.query(MarketingCampaign).count(),
                    'support_tickets': session.query(SupportTicket).count(),
                    'invoices': session.query(Invoice).count(),
                    'revenue_targets': session.query(RevenueTarget).count(),
                    'customer_interactions': session.query(CustomerInteraction).count(),
                }
        except Exception as e:
            print(f"Error getting table counts: {e}")

        return counts

    def print_table_summary(self):
        """Print a summary of all tables and their row counts"""
        counts = self.get_table_counts()

        if counts:
            print("\n" + "="*50)
            print("Database Table Summary")
            print("="*50)
            for table_name, count in counts.items():
                print(f"  {table_name:.<40} {count:>6} rows")
            print(f"  {'TOTAL':.>40} {sum(counts.values()):>6} rows")
            print("="*50 + "\n")


# Create a global database manager instance
db_manager = DatabaseManager()


# Helper function for quick session access
def get_db_session():
    """Get a database session (for use in Streamlit or scripts)"""
    return db_manager.get_session()


if __name__ == "__main__":
    """Test database connection and setup"""
    print("Testing database connection...\n")

    # Initialize database
    if db_manager.initialize():
        # Test connection
        db_manager.test_connection()

        # Create tables
        db_manager.create_tables()

        # Print summary
        db_manager.print_table_summary()

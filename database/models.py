"""
SQLAlchemy ORM Models for Business Intelligence Demo
"""
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Column, Integer, String, Date, DateTime, Numeric, Boolean,
    Text, ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Employee(Base):
    __tablename__ = 'employees'

    employee_id = Column(Integer, primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    role = Column(String(100))  # 'Sales Rep', 'Account Manager', 'Consultant', 'Support Engineer'
    department = Column(String(100))  # 'Sales', 'Consulting', 'Support', 'Marketing'
    region = Column(String(50))
    hire_date = Column(Date)
    employment_status = Column(String(20), default='Active')  # 'Active', 'Inactive'
    manager_id = Column(Integer, ForeignKey('employees.employee_id'))
    annual_quota = Column(Numeric(12, 2))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    manager = relationship('Employee', remote_side=[employee_id], backref='direct_reports')
    customers = relationship('Customer', back_populates='account_manager')
    sales = relationship('SalesTransaction', back_populates='sales_rep')
    projects = relationship('Project', back_populates='lead_consultant')
    support_tickets = relationship('SupportTicket', back_populates='assigned_engineer')
    interactions = relationship('CustomerInteraction', back_populates='employee')

    __table_args__ = (
        Index('idx_employees_role', 'role'),
    )

    def __repr__(self):
        return f"<Employee(id={self.employee_id}, name='{self.first_name} {self.last_name}', role='{self.role}')>"


class Customer(Base):
    __tablename__ = 'customers'

    customer_id = Column(Integer, primary_key=True)
    company_name = Column(String(200), nullable=False)
    industry = Column(String(100))
    company_size = Column(String(50))  # 'SMB', 'Mid-Market', 'Enterprise'
    region = Column(String(50))
    country = Column(String(100))
    acquisition_date = Column(Date)
    customer_lifetime_value = Column(Numeric(12, 2))
    account_status = Column(String(20), default='Active')  # 'Active', 'Churned', 'At Risk'
    account_manager_id = Column(Integer, ForeignKey('employees.employee_id'))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    account_manager = relationship('Employee', back_populates='customers')
    sales_transactions = relationship('SalesTransaction', back_populates='customer')
    projects = relationship('Project', back_populates='customer')
    support_tickets = relationship('SupportTicket', back_populates='customer')
    invoices = relationship('Invoice', back_populates='customer')
    interactions = relationship('CustomerInteraction', back_populates='customer')

    __table_args__ = (
        Index('idx_customers_status', 'account_status'),
    )

    def __repr__(self):
        return f"<Customer(id={self.customer_id}, name='{self.company_name}', status='{self.account_status}')>"


class Product(Base):
    __tablename__ = 'products'

    product_id = Column(Integer, primary_key=True)
    product_name = Column(String(200), nullable=False)
    product_category = Column(String(50))  # 'Software License', 'Cloud Service', 'Consulting', 'Training', 'Support'
    product_type = Column(String(50))  # 'One-time', 'Subscription', 'Hourly'
    unit_price = Column(Numeric(10, 2))
    cost_of_goods = Column(Numeric(10, 2))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    sales_transactions = relationship('SalesTransaction', back_populates='product')
    support_tickets = relationship('SupportTicket', back_populates='product')

    def __repr__(self):
        return f"<Product(id={self.product_id}, name='{self.product_name}', category='{self.product_category}')>"


class SalesTransaction(Base):
    __tablename__ = 'sales_transactions'

    transaction_id = Column(Integer, primary_key=True)
    transaction_date = Column(Date, nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.customer_id'))
    product_id = Column(Integer, ForeignKey('products.product_id'))
    sales_rep_id = Column(Integer, ForeignKey('employees.employee_id'))
    quantity = Column(Integer)
    unit_price = Column(Numeric(10, 2))
    discount_percentage = Column(Numeric(5, 2), default=0)
    total_amount = Column(Numeric(12, 2))
    deal_stage = Column(String(50), default='Closed Won')  # 'Closed Won', 'Closed Lost', 'In Progress'
    payment_status = Column(String(50), default='Paid')  # 'Paid', 'Pending', 'Overdue'
    invoice_id = Column(Integer)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship('Customer', back_populates='sales_transactions')
    product = relationship('Product', back_populates='sales_transactions')
    sales_rep = relationship('Employee', back_populates='sales')

    __table_args__ = (
        Index('idx_sales_date', 'transaction_date'),
        Index('idx_sales_customer', 'customer_id'),
        Index('idx_sales_product', 'product_id'),
    )

    def __repr__(self):
        return f"<SalesTransaction(id={self.transaction_id}, amount={self.total_amount}, date={self.transaction_date})>"


class Project(Base):
    __tablename__ = 'projects'

    project_id = Column(Integer, primary_key=True)
    project_name = Column(String(200), nullable=False)
    customer_id = Column(Integer, ForeignKey('customers.customer_id'))
    project_type = Column(String(100))  # 'Migration', 'Implementation', 'Optimization', 'Training'
    start_date = Column(Date)
    end_date = Column(Date)
    estimated_end_date = Column(Date)
    project_value = Column(Numeric(12, 2))
    project_status = Column(String(50))  # 'Planning', 'In Progress', 'On Hold', 'Completed', 'Cancelled'
    lead_consultant_id = Column(Integer, ForeignKey('employees.employee_id'))
    actual_hours = Column(Integer)
    estimated_hours = Column(Integer)
    customer_satisfaction_score = Column(Numeric(3, 2))  # 1.0 to 5.0
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship('Customer', back_populates='projects')
    lead_consultant = relationship('Employee', back_populates='projects')

    __table_args__ = (
        Index('idx_projects_customer', 'customer_id'),
    )

    def __repr__(self):
        return f"<Project(id={self.project_id}, name='{self.project_name}', status='{self.project_status}')>"


class MarketingCampaign(Base):
    __tablename__ = 'marketing_campaigns'

    campaign_id = Column(Integer, primary_key=True)
    campaign_name = Column(String(200), nullable=False)
    campaign_type = Column(String(50))  # 'Email', 'Webinar', 'Conference', 'Digital Ads', 'Content'
    start_date = Column(Date)
    end_date = Column(Date)
    budget = Column(Numeric(10, 2))
    actual_spend = Column(Numeric(10, 2))
    target_region = Column(String(50))
    target_segment = Column(String(50))
    leads_generated = Column(Integer, default=0)
    opportunities_created = Column(Integer, default=0)
    deals_closed = Column(Integer, default=0)
    revenue_generated = Column(Numeric(12, 2), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<MarketingCampaign(id={self.campaign_id}, name='{self.campaign_name}', type='{self.campaign_type}')>"


class SupportTicket(Base):
    __tablename__ = 'support_tickets'

    ticket_id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.customer_id'))
    product_id = Column(Integer, ForeignKey('products.product_id'))
    ticket_date = Column(Date, nullable=False)
    priority = Column(String(20))  # 'Low', 'Medium', 'High', 'Critical'
    category = Column(String(100))  # 'Bug', 'Feature Request', 'Configuration', 'Performance', 'Training'
    status = Column(String(50))  # 'Open', 'In Progress', 'Resolved', 'Closed'
    assigned_to = Column(Integer, ForeignKey('employees.employee_id'))
    resolution_time_hours = Column(Integer)
    customer_satisfaction = Column(Integer)  # 1-5 rating
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)

    # Relationships
    customer = relationship('Customer', back_populates='support_tickets')
    product = relationship('Product', back_populates='support_tickets')
    assigned_engineer = relationship('Employee', back_populates='support_tickets')

    __table_args__ = (
        Index('idx_support_customer', 'customer_id'),
        Index('idx_support_date', 'ticket_date'),
    )

    def __repr__(self):
        return f"<SupportTicket(id={self.ticket_id}, priority='{self.priority}', status='{self.status}')>"


class Invoice(Base):
    __tablename__ = 'invoices'

    invoice_id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.customer_id'))
    invoice_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    total_amount = Column(Numeric(12, 2))
    paid_amount = Column(Numeric(12, 2), default=0)
    payment_status = Column(String(50), default='Unpaid')  # 'Unpaid', 'Partially Paid', 'Paid', 'Overdue'
    payment_date = Column(Date)
    payment_method = Column(String(50))  # 'Bank Transfer', 'Credit Card', 'Wire'
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship('Customer', back_populates='invoices')

    def __repr__(self):
        return f"<Invoice(id={self.invoice_id}, amount={self.total_amount}, status='{self.payment_status}')>"


class RevenueTarget(Base):
    __tablename__ = 'revenue_targets'

    target_id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False)
    quarter = Column(Integer, nullable=False)
    region = Column(String(50))
    product_category = Column(String(50))
    target_amount = Column(Numeric(12, 2))
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('year', 'quarter', 'region', 'product_category', name='uq_revenue_targets'),
    )

    def __repr__(self):
        return f"<RevenueTarget(Q{self.quarter} {self.year}, region='{self.region}', target={self.target_amount})>"


class CustomerInteraction(Base):
    __tablename__ = 'customer_interactions'

    interaction_id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.customer_id'))
    interaction_date = Column(Date, nullable=False)
    interaction_type = Column(String(50))  # 'Call', 'Email', 'Meeting', 'Demo', 'Support'
    employee_id = Column(Integer, ForeignKey('employees.employee_id'))
    notes = Column(Text)
    next_action = Column(String(200))
    next_action_date = Column(Date)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship('Customer', back_populates='interactions')
    employee = relationship('Employee', back_populates='interactions')

    __table_args__ = (
        Index('idx_interactions_customer', 'customer_id'),
    )

    def __repr__(self):
        return f"<CustomerInteraction(id={self.interaction_id}, type='{self.interaction_type}', date={self.interaction_date})>"

"""
Mock Data Generator for Business Intelligence Demo

Generates realistic business data with:
- 50 employees across different roles
- 100 customers across regions and industries
- 20 products in various categories
- 1000+ sales transactions over 24 months
- Support tickets, projects, campaigns, invoices, and interactions
"""
import random
import sys
from pathlib import Path
from datetime import datetime, timedelta, date
from decimal import Decimal
from faker import Faker

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from database.models import (
    Base, Employee, Customer, Product, SalesTransaction,
    Project, MarketingCampaign, SupportTicket, Invoice,
    RevenueTarget, CustomerInteraction
)
from utils.db_connection import db_manager

# Initialize Faker with seed for reproducibility
fake = Faker()
Faker.seed(42)
random.seed(42)

# Configuration
START_DATE = date(2023, 1, 1)
END_DATE = date(2024, 12, 31)

# Reference data
REGIONS = ['North America', 'EMEA', 'APAC', 'LATAM']
COUNTRIES = {
    'North America': ['USA', 'Canada', 'Mexico'],
    'EMEA': ['UK', 'Germany', 'France', 'Netherlands', 'Spain'],
    'APAC': ['Singapore', 'Japan', 'Australia', 'India', 'China'],
    'LATAM': ['Brazil', 'Mexico', 'Argentina', 'Chile']
}
INDUSTRIES = ['Technology', 'Finance', 'Healthcare', 'Retail', 'Manufacturing', 'Education', 'Telecom']
COMPANY_SIZES = ['SMB', 'Mid-Market', 'Enterprise']

PRODUCT_CATEGORIES = ['Software License', 'Cloud Service', 'Consulting', 'Training', 'Support']
PRODUCT_TYPES = {'Software License': 'One-time', 'Cloud Service': 'Subscription',
                 'Consulting': 'Hourly', 'Training': 'One-time', 'Support': 'Subscription'}

DEPARTMENTS = ['Sales', 'Consulting', 'Support', 'Marketing']
ROLES = {
    'Sales': ['Sales Rep', 'Account Manager', 'Sales Manager'],
    'Consulting': ['Consultant', 'Senior Consultant', 'Consulting Manager'],
    'Support': ['Support Engineer', 'Senior Support Engineer', 'Support Manager'],
    'Marketing': ['Marketing Specialist', 'Marketing Manager']
}


def random_date(start: date, end: date) -> date:
    """Generate a random date between start and end"""
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, delta))


def generate_employees(session, count=50):
    """Generate employee records"""
    print(f"Generating {count} employees...")
    employees = []

    for i in range(count):
        dept = random.choice(DEPARTMENTS)
        role = random.choice(ROLES[dept])
        region = random.choice(REGIONS)

        employee = Employee(
            first_name=fake.first_name(),
            last_name=fake.last_name(),
            email=fake.email(),
            role=role,
            department=dept,
            region=region,
            hire_date=random_date(date(2015, 1, 1), date(2024, 1, 1)),
            employment_status='Active' if random.random() > 0.05 else 'Inactive',
            annual_quota=Decimal(random.randint(500000, 2000000)) if dept == 'Sales' else None
        )
        employees.append(employee)

    session.add_all(employees)
    session.commit()

    # Assign managers (after employees are created with IDs)
    for employee in employees:
        if 'Manager' not in employee.role:
            # Find a manager in the same department
            potential_managers = [e for e in employees
                                if e.department == employee.department
                                and 'Manager' in e.role
                                and e.employee_id != employee.employee_id]
            if potential_managers:
                employee.manager_id = random.choice(potential_managers).employee_id

    session.commit()
    print(f"✓ Created {len(employees)} employees")
    return employees


def generate_customers(session, employees, count=100):
    """Generate customer records"""
    print(f"Generating {count} customers...")
    customers = []
    account_managers = [e for e in employees if e.role == 'Account Manager']

    for i in range(count):
        region = random.choice(REGIONS)
        country = random.choice(COUNTRIES[region])
        industry = random.choice(INDUSTRIES)
        company_size = random.choice(COMPANY_SIZES)
        acq_date = random_date(date(2020, 1, 1), date(2024, 6, 1))

        # Determine account status (most active, some at risk, few churned)
        status_roll = random.random()
        if status_roll > 0.95:
            status = 'Churned'
        elif status_roll > 0.85:
            status = 'At Risk'
        else:
            status = 'Active'

        customer = Customer(
            company_name=fake.company(),
            industry=industry,
            company_size=company_size,
            region=region,
            country=country,
            acquisition_date=acq_date,
            customer_lifetime_value=Decimal(random.randint(10000, 1000000)),
            account_status=status,
            account_manager_id=random.choice(account_managers).employee_id if account_managers else None
        )
        customers.append(customer)

    session.add_all(customers)
    session.commit()
    print(f"✓ Created {len(customers)} customers")
    return customers


def generate_products(session, count=20):
    """Generate product catalog"""
    print(f"Generating {count} products...")
    products = []

    product_names = {
        'Software License': ['Enterprise CRM', 'Analytics Platform', 'Security Suite', 'ERP System'],
        'Cloud Service': ['Cloud Storage Pro', 'Data Warehouse', 'API Gateway', 'ML Platform'],
        'Consulting': ['Implementation Services', 'Migration Services', 'Optimization Services'],
        'Training': ['Admin Training', 'Developer Training', 'Power User Training'],
        'Support': ['Premium Support', 'Enterprise Support', 'Standard Support']
    }

    for category in PRODUCT_CATEGORIES:
        for name in product_names[category]:
            price_range = {
                'Software License': (5000, 50000),
                'Cloud Service': (500, 5000),
                'Consulting': (150, 300),
                'Training': (1000, 5000),
                'Support': (200, 2000)
            }

            price = Decimal(random.randint(*price_range[category]))
            cost = price * Decimal(random.uniform(0.3, 0.6))

            product = Product(
                product_name=name,
                product_category=category,
                product_type=PRODUCT_TYPES[category],
                unit_price=price,
                cost_of_goods=cost,
                is_active=random.random() > 0.1
            )
            products.append(product)

    session.add_all(products)
    session.commit()
    print(f"✓ Created {len(products)} products")
    return products


def generate_sales_transactions(session, customers, products, employees, count=1200):
    """Generate sales transactions with growth pattern"""
    print(f"Generating {count} sales transactions...")
    transactions = []
    sales_reps = [e for e in employees if e.role in ['Sales Rep', 'Account Manager']]

    # Generate more sales in 2024 to show growth
    for i in range(count):
        # Bias towards 2024 for growth trend
        if random.random() > 0.4:  # 60% in 2024
            trans_date = random_date(date(2024, 1, 1), END_DATE)
        else:  # 40% in 2023
            trans_date = random_date(START_DATE, date(2023, 12, 31))

        customer = random.choice(customers)
        product = random.choice([p for p in products if p.is_active])
        sales_rep = random.choice(sales_reps) if sales_reps else None

        quantity = random.randint(1, 10) if product.product_type != 'Hourly' else random.randint(20, 200)
        unit_price = product.unit_price
        discount = Decimal(random.choice([0, 0, 0, 5, 10, 15]))  # Most have no discount
        total = unit_price * quantity * (1 - discount / 100)

        transaction = SalesTransaction(
            transaction_date=trans_date,
            customer_id=customer.customer_id,
            product_id=product.product_id,
            sales_rep_id=sales_rep.employee_id if sales_rep else None,
            quantity=quantity,
            unit_price=unit_price,
            discount_percentage=discount,
            total_amount=total,
            deal_stage='Closed Won',
            payment_status=random.choice(['Paid', 'Paid', 'Paid', 'Pending'])
        )
        transactions.append(transaction)

    session.add_all(transactions)
    session.commit()
    print(f"✓ Created {len(transactions)} sales transactions")
    return transactions


def generate_projects(session, customers, employees, count=150):
    """Generate consulting projects"""
    print(f"Generating {count} projects...")
    projects = []
    consultants = [e for e in employees if 'Consultant' in e.role]

    project_types = ['Migration', 'Implementation', 'Optimization', 'Training']
    statuses = ['Completed', 'In Progress', 'Planning', 'On Hold']

    for i in range(count):
        customer = random.choice(customers)
        consultant = random.choice(consultants) if consultants else None
        start_date = random_date(date(2023, 1, 1), date(2024, 11, 1))
        estimated_hours = random.randint(40, 500)
        actual_hours = estimated_hours + random.randint(-50, 100)
        status = random.choice(statuses)

        # Calculate end date based on status
        if status == 'Completed':
            end_date = start_date + timedelta(days=random.randint(30, 180))
        elif status == 'In Progress':
            end_date = None
        else:
            end_date = None

        project = Project(
            project_name=f"{customer.company_name} {random.choice(project_types)}",
            customer_id=customer.customer_id,
            project_type=random.choice(project_types),
            start_date=start_date,
            end_date=end_date,
            estimated_end_date=start_date + timedelta(days=random.randint(60, 180)),
            project_value=Decimal(random.randint(50000, 500000)),
            project_status=status,
            lead_consultant_id=consultant.employee_id if consultant else None,
            actual_hours=actual_hours if status == 'Completed' else None,
            estimated_hours=estimated_hours,
            customer_satisfaction_score=Decimal(random.uniform(3.5, 5.0)) if status == 'Completed' else None
        )
        projects.append(project)

    session.add_all(projects)
    session.commit()
    print(f"✓ Created {len(projects)} projects")
    return projects


def generate_marketing_campaigns(session, count=30):
    """Generate marketing campaigns"""
    print(f"Generating {count} marketing campaigns...")
    campaigns = []

    campaign_types = ['Email', 'Webinar', 'Conference', 'Digital Ads', 'Content']
    campaign_names = {
        'Email': ['Q1 Product Launch', 'Customer Success Stories', 'Feature Announcement'],
        'Webinar': ['Cloud Migration Best Practices', 'AI in Business', 'Security Workshop'],
        'Conference': ['Industry Summit', 'Tech Conference', 'Partner Event'],
        'Digital Ads': ['Google Ads Campaign', 'LinkedIn Campaign', 'Retargeting Campaign'],
        'Content': ['Blog Series', 'Whitepaper Campaign', 'Video Series']
    }

    for i in range(count):
        camp_type = random.choice(campaign_types)
        name = random.choice(campaign_names[camp_type])
        start = random_date(date(2023, 1, 1), date(2024, 10, 1))
        end = start + timedelta(days=random.randint(14, 90))
        budget = Decimal(random.randint(10000, 100000))
        actual_spend = budget * Decimal(random.uniform(0.7, 1.1))

        leads = random.randint(50, 500)
        opps = int(leads * random.uniform(0.1, 0.3))
        deals = int(opps * random.uniform(0.2, 0.4))
        revenue = Decimal(random.randint(50000, 500000)) if deals > 0 else 0

        campaign = MarketingCampaign(
            campaign_name=f"{name} - {start.strftime('%b %Y')}",
            campaign_type=camp_type,
            start_date=start,
            end_date=end,
            budget=budget,
            actual_spend=actual_spend,
            target_region=random.choice(REGIONS),
            target_segment=random.choice(COMPANY_SIZES),
            leads_generated=leads,
            opportunities_created=opps,
            deals_closed=deals,
            revenue_generated=revenue
        )
        campaigns.append(campaign)

    session.add_all(campaigns)
    session.commit()
    print(f"✓ Created {len(campaigns)} marketing campaigns")
    return campaigns


def generate_support_tickets(session, customers, products, employees, count=500):
    """Generate support tickets"""
    print(f"Generating {count} support tickets...")
    tickets = []
    support_engineers = [e for e in employees if 'Support' in e.role]

    priorities = ['Low', 'Medium', 'High', 'Critical']
    categories = ['Bug', 'Feature Request', 'Configuration', 'Performance', 'Training']
    statuses = ['Closed', 'Resolved', 'In Progress', 'Open']

    for i in range(count):
        customer = random.choice(customers)
        product = random.choice(products)
        engineer = random.choice(support_engineers) if support_engineers else None
        ticket_date = random_date(START_DATE, END_DATE)
        priority = random.choice(priorities)
        status = random.choice(statuses)

        # Higher priority tickets get resolved faster
        if status in ['Resolved', 'Closed']:
            resolution_hours = random.randint(1, 48) if priority in ['High', 'Critical'] else random.randint(4, 120)
            resolved_at = datetime.combine(ticket_date, datetime.min.time()) + timedelta(hours=resolution_hours)
            satisfaction = random.randint(3, 5) if priority != 'Critical' else random.randint(2, 5)
        else:
            resolution_hours = None
            resolved_at = None
            satisfaction = None

        ticket = SupportTicket(
            customer_id=customer.customer_id,
            product_id=product.product_id,
            ticket_date=ticket_date,
            priority=priority,
            category=random.choice(categories),
            status=status,
            assigned_to=engineer.employee_id if engineer else None,
            resolution_time_hours=resolution_hours,
            customer_satisfaction=satisfaction,
            resolved_at=resolved_at
        )
        tickets.append(ticket)

    session.add_all(tickets)
    session.commit()
    print(f"✓ Created {len(tickets)} support tickets")
    return tickets


def generate_invoices(session, customers, count=800):
    """Generate invoices"""
    print(f"Generating {count} invoices...")
    invoices = []

    payment_statuses = ['Paid', 'Paid', 'Paid', 'Partially Paid', 'Unpaid', 'Overdue']
    payment_methods = ['Bank Transfer', 'Credit Card', 'Wire']

    for i in range(count):
        customer = random.choice(customers)
        invoice_date = random_date(START_DATE, END_DATE)
        due_date = invoice_date + timedelta(days=30)
        total = Decimal(random.randint(5000, 100000))
        status = random.choice(payment_statuses)

        if status == 'Paid':
            paid_amount = total
            payment_date = invoice_date + timedelta(days=random.randint(1, 30))
            method = random.choice(payment_methods)
        elif status == 'Partially Paid':
            paid_amount = total * Decimal(random.uniform(0.2, 0.8))
            payment_date = invoice_date + timedelta(days=random.randint(1, 40))
            method = random.choice(payment_methods)
        else:
            paid_amount = 0
            payment_date = None
            method = None

        invoice = Invoice(
            customer_id=customer.customer_id,
            invoice_date=invoice_date,
            due_date=due_date,
            total_amount=total,
            paid_amount=paid_amount,
            payment_status=status,
            payment_date=payment_date,
            payment_method=method
        )
        invoices.append(invoice)

    session.add_all(invoices)
    session.commit()
    print(f"✓ Created {len(invoices)} invoices")
    return invoices


def generate_revenue_targets(session):
    """Generate revenue targets for regions and product categories"""
    print("Generating revenue targets...")
    targets = []

    for year in [2023, 2024]:
        for quarter in [1, 2, 3, 4]:
            for region in REGIONS:
                for category in PRODUCT_CATEGORIES:
                    # Higher targets in 2024
                    base_target = Decimal(random.randint(200000, 1000000))
                    if year == 2024:
                        base_target *= Decimal(1.2)  # 20% growth target

                    target = RevenueTarget(
                        year=year,
                        quarter=quarter,
                        region=region,
                        product_category=category,
                        target_amount=base_target
                    )
                    targets.append(target)

    session.add_all(targets)
    session.commit()
    print(f"✓ Created {len(targets)} revenue targets")
    return targets


def generate_customer_interactions(session, customers, employees, count=2000):
    """Generate customer interaction logs"""
    print(f"Generating {count} customer interactions...")
    interactions = []

    interaction_types = ['Call', 'Email', 'Meeting', 'Demo', 'Support']

    for i in range(count):
        customer = random.choice(customers)
        employee = random.choice(employees)
        interaction_date = random_date(START_DATE, END_DATE)

        interaction = CustomerInteraction(
            customer_id=customer.customer_id,
            interaction_date=interaction_date,
            interaction_type=random.choice(interaction_types),
            employee_id=employee.employee_id,
            notes=fake.sentence(nb_words=10),
            next_action=fake.sentence(nb_words=6) if random.random() > 0.5 else None,
            next_action_date=interaction_date + timedelta(days=random.randint(7, 30)) if random.random() > 0.5 else None
        )
        interactions.append(interaction)

    session.add_all(interactions)
    session.commit()
    print(f"✓ Created {len(interactions)} customer interactions")
    return interactions


def main():
    """Main execution function"""
    print("\n" + "="*60)
    print(" AI Business Intelligence Demo - Mock Data Generator")
    print("="*60 + "\n")

    # Initialize database
    print("Initializing database connection...")
    if not db_manager.initialize():
        print("Failed to initialize database. Please check your configuration.")
        return

    # Test connection
    if not db_manager.test_connection():
        print("Failed to connect to database. Please check if PostgreSQL is running.")
        return

    # Create tables
    print("\nCreating database tables...")
    db_manager.create_tables()

    # Generate data
    print("\nGenerating mock data...\n")

    with db_manager.get_session() as session:
        # Generate in order to respect foreign key constraints
        employees = generate_employees(session, count=50)
        customers = generate_customers(session, employees, count=100)
        products = generate_products(session, count=20)
        transactions = generate_sales_transactions(session, customers, products, employees, count=1200)
        projects = generate_projects(session, customers, employees, count=150)
        campaigns = generate_marketing_campaigns(session, count=30)
        tickets = generate_support_tickets(session, customers, products, employees, count=500)
        invoices = generate_invoices(session, customers, count=800)
        targets = generate_revenue_targets(session)
        interactions = generate_customer_interactions(session, customers, employees, count=2000)

    # Print summary
    print("\n" + "="*60)
    print(" Data Generation Complete!")
    print("="*60)
    db_manager.print_table_summary()
    print("✓ Mock data generation successful!")
    print("✓ Ready to run: streamlit run app.py\n")


if __name__ == "__main__":
    main()

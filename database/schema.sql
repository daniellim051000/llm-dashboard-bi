-- Business Intelligence Demo Database Schema
-- Drop tables if they exist (for clean recreation)
DROP TABLE IF EXISTS customer_interactions CASCADE;
DROP TABLE IF EXISTS revenue_targets CASCADE;
DROP TABLE IF EXISTS invoices CASCADE;
DROP TABLE IF EXISTS support_tickets CASCADE;
DROP TABLE IF EXISTS marketing_campaigns CASCADE;
DROP TABLE IF EXISTS projects CASCADE;
DROP TABLE IF EXISTS sales_transactions CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS employees CASCADE;

-- 1. Employees (must be created first due to foreign key dependencies)
CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    role VARCHAR(100), -- 'Sales Rep', 'Account Manager', 'Consultant', 'Support Engineer'
    department VARCHAR(100), -- 'Sales', 'Consulting', 'Support', 'Marketing'
    region VARCHAR(50),
    hire_date DATE,
    employment_status VARCHAR(20) DEFAULT 'Active', -- 'Active', 'Inactive'
    manager_id INT REFERENCES employees(employee_id),
    annual_quota DECIMAL(12,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Customers
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    company_name VARCHAR(200) NOT NULL,
    industry VARCHAR(100),
    company_size VARCHAR(50), -- 'SMB', 'Mid-Market', 'Enterprise'
    region VARCHAR(50),
    country VARCHAR(100),
    acquisition_date DATE,
    customer_lifetime_value DECIMAL(12,2),
    account_status VARCHAR(20) DEFAULT 'Active', -- 'Active', 'Churned', 'At Risk'
    account_manager_id INT REFERENCES employees(employee_id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. Products
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(200) NOT NULL,
    product_category VARCHAR(50), -- 'Software License', 'Cloud Service', 'Consulting', 'Training', 'Support'
    product_type VARCHAR(50), -- 'One-time', 'Subscription', 'Hourly'
    unit_price DECIMAL(10,2),
    cost_of_goods DECIMAL(10,2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Sales Transactions
CREATE TABLE sales_transactions (
    transaction_id SERIAL PRIMARY KEY,
    transaction_date DATE NOT NULL,
    customer_id INT REFERENCES customers(customer_id),
    product_id INT REFERENCES products(product_id),
    sales_rep_id INT REFERENCES employees(employee_id),
    quantity INT,
    unit_price DECIMAL(10,2),
    discount_percentage DECIMAL(5,2) DEFAULT 0,
    total_amount DECIMAL(12,2),
    deal_stage VARCHAR(50) DEFAULT 'Closed Won', -- 'Closed Won', 'Closed Lost', 'In Progress'
    payment_status VARCHAR(50) DEFAULT 'Paid', -- 'Paid', 'Pending', 'Overdue'
    invoice_id INT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 5. Projects (Consulting/Implementation)
CREATE TABLE projects (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(200) NOT NULL,
    customer_id INT REFERENCES customers(customer_id),
    project_type VARCHAR(100), -- 'Migration', 'Implementation', 'Optimization', 'Training'
    start_date DATE,
    end_date DATE,
    estimated_end_date DATE,
    project_value DECIMAL(12,2),
    project_status VARCHAR(50), -- 'Planning', 'In Progress', 'On Hold', 'Completed', 'Cancelled'
    lead_consultant_id INT REFERENCES employees(employee_id),
    actual_hours INT,
    estimated_hours INT,
    customer_satisfaction_score DECIMAL(3,2), -- 1.0 to 5.0
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Marketing Campaigns
CREATE TABLE marketing_campaigns (
    campaign_id SERIAL PRIMARY KEY,
    campaign_name VARCHAR(200) NOT NULL,
    campaign_type VARCHAR(50), -- 'Email', 'Webinar', 'Conference', 'Digital Ads', 'Content'
    start_date DATE,
    end_date DATE,
    budget DECIMAL(10,2),
    actual_spend DECIMAL(10,2),
    target_region VARCHAR(50),
    target_segment VARCHAR(50),
    leads_generated INT DEFAULT 0,
    opportunities_created INT DEFAULT 0,
    deals_closed INT DEFAULT 0,
    revenue_generated DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 7. Support Tickets
CREATE TABLE support_tickets (
    ticket_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    product_id INT REFERENCES products(product_id),
    ticket_date DATE NOT NULL,
    priority VARCHAR(20), -- 'Low', 'Medium', 'High', 'Critical'
    category VARCHAR(100), -- 'Bug', 'Feature Request', 'Configuration', 'Performance', 'Training'
    status VARCHAR(50), -- 'Open', 'In Progress', 'Resolved', 'Closed'
    assigned_to INT REFERENCES employees(employee_id),
    resolution_time_hours INT,
    customer_satisfaction INT, -- 1-5 rating
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);

-- 8. Invoices
CREATE TABLE invoices (
    invoice_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    invoice_date DATE NOT NULL,
    due_date DATE NOT NULL,
    total_amount DECIMAL(12,2),
    paid_amount DECIMAL(12,2) DEFAULT 0,
    payment_status VARCHAR(50) DEFAULT 'Unpaid', -- 'Unpaid', 'Partially Paid', 'Paid', 'Overdue'
    payment_date DATE,
    payment_method VARCHAR(50), -- 'Bank Transfer', 'Credit Card', 'Wire'
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 9. Revenue Targets
CREATE TABLE revenue_targets (
    target_id SERIAL PRIMARY KEY,
    year INT NOT NULL,
    quarter INT NOT NULL,
    region VARCHAR(50),
    product_category VARCHAR(50),
    target_amount DECIMAL(12,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(year, quarter, region, product_category)
);

-- 10. Customer Interactions
CREATE TABLE customer_interactions (
    interaction_id SERIAL PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    interaction_date DATE NOT NULL,
    interaction_type VARCHAR(50), -- 'Call', 'Email', 'Meeting', 'Demo', 'Support'
    employee_id INT REFERENCES employees(employee_id),
    notes TEXT,
    next_action VARCHAR(200),
    next_action_date DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better query performance
CREATE INDEX idx_sales_date ON sales_transactions(transaction_date);
CREATE INDEX idx_sales_customer ON sales_transactions(customer_id);
CREATE INDEX idx_sales_product ON sales_transactions(product_id);
CREATE INDEX idx_projects_customer ON projects(customer_id);
CREATE INDEX idx_support_customer ON support_tickets(customer_id);
CREATE INDEX idx_support_date ON support_tickets(ticket_date);
CREATE INDEX idx_interactions_customer ON customer_interactions(customer_id);
CREATE INDEX idx_customers_status ON customers(account_status);
CREATE INDEX idx_employees_role ON employees(role);

-- Create a view for easy revenue reporting
CREATE VIEW revenue_summary AS
SELECT
    DATE_TRUNC('month', transaction_date) as month,
    SUM(total_amount) as total_revenue,
    COUNT(DISTINCT customer_id) as unique_customers,
    COUNT(*) as transaction_count
FROM sales_transactions
WHERE deal_stage = 'Closed Won'
GROUP BY DATE_TRUNC('month', transaction_date)
ORDER BY month DESC;

-- Create a view for customer health
CREATE VIEW customer_health AS
SELECT
    c.customer_id,
    c.company_name,
    c.account_status,
    COUNT(DISTINCT st.ticket_id) as total_tickets,
    COUNT(DISTINCT CASE WHEN st.priority IN ('High', 'Critical') THEN st.ticket_id END) as critical_tickets,
    AVG(st.customer_satisfaction) as avg_satisfaction,
    MAX(st.ticket_date) as last_ticket_date,
    SUM(s.total_amount) as total_revenue
FROM customers c
LEFT JOIN support_tickets st ON c.customer_id = st.customer_id
LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id AND s.deal_stage = 'Closed Won'
GROUP BY c.customer_id, c.company_name, c.account_status;

"""
Common SQL queries for business intelligence

This module provides pre-built queries for common analytics tasks.
Use these as examples or starting points for custom queries.
"""


# Revenue Analysis Queries

QUARTERLY_REVENUE_COMPARISON = """
-- Compare revenue across quarters
SELECT
    EXTRACT(YEAR FROM transaction_date) as year,
    EXTRACT(QUARTER FROM transaction_date) as quarter,
    SUM(total_amount) as total_revenue,
    COUNT(*) as transaction_count,
    COUNT(DISTINCT customer_id) as unique_customers,
    AVG(total_amount) as avg_deal_size
FROM sales_transactions
WHERE deal_stage = 'Closed Won'
    AND transaction_date >= '{start_date}'
    AND transaction_date < '{end_date}'
GROUP BY year, quarter
ORDER BY year, quarter;
"""

MONTHLY_REVENUE_TREND = """
-- Monthly revenue trend
SELECT
    DATE_TRUNC('month', transaction_date) as month,
    SUM(total_amount) as revenue,
    COUNT(*) as deals,
    AVG(total_amount) as avg_deal_size
FROM sales_transactions
WHERE deal_stage = 'Closed Won'
GROUP BY month
ORDER BY month;
"""

# Customer Analysis Queries

TOP_CUSTOMERS_BY_REVENUE = """
-- Top customers by total revenue
SELECT
    c.customer_id,
    c.company_name,
    c.industry,
    c.region,
    c.account_status,
    SUM(s.total_amount) as total_revenue,
    COUNT(s.transaction_id) as transaction_count,
    MAX(s.transaction_date) as last_purchase_date
FROM customers c
LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id
WHERE s.deal_stage = 'Closed Won'
GROUP BY c.customer_id, c.company_name, c.industry, c.region, c.account_status
ORDER BY total_revenue DESC
LIMIT {limit};
"""

AT_RISK_CUSTOMERS = """
-- Identify customers at risk of churning
SELECT
    c.customer_id,
    c.company_name,
    c.account_status,
    COUNT(DISTINCT st.ticket_id) as total_tickets,
    COUNT(DISTINCT CASE WHEN st.priority IN ('High', 'Critical') THEN st.ticket_id END) as critical_tickets,
    MAX(st.ticket_date) as last_ticket_date,
    AVG(st.customer_satisfaction) as avg_satisfaction,
    MAX(s.transaction_date) as last_purchase_date,
    CURRENT_DATE - MAX(s.transaction_date) as days_since_purchase
FROM customers c
LEFT JOIN support_tickets st ON c.customer_id = st.customer_id
LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id AND s.deal_stage = 'Closed Won'
WHERE c.account_status IN ('Active', 'At Risk')
GROUP BY c.customer_id, c.company_name, c.account_status
HAVING COUNT(DISTINCT CASE WHEN st.priority IN ('High', 'Critical') THEN st.ticket_id END) > 0
    OR CURRENT_DATE - MAX(s.transaction_date) > 90
ORDER BY critical_tickets DESC, days_since_purchase DESC;
"""

# Product Performance Queries

PRODUCT_PERFORMANCE_BY_CATEGORY = """
-- Product performance by category
SELECT
    p.product_category,
    COUNT(DISTINCT p.product_id) as product_count,
    SUM(s.total_amount) as total_revenue,
    COUNT(s.transaction_id) as transaction_count,
    AVG(s.total_amount) as avg_deal_size
FROM products p
LEFT JOIN sales_transactions s ON p.product_id = s.product_id
WHERE s.deal_stage = 'Closed Won'
GROUP BY p.product_category
ORDER BY total_revenue DESC;
"""

# Regional Analysis Queries

REGIONAL_PERFORMANCE = """
-- Revenue and customer metrics by region
SELECT
    c.region,
    COUNT(DISTINCT c.customer_id) as customer_count,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_deal_size,
    COUNT(s.transaction_id) as transaction_count
FROM customers c
LEFT JOIN sales_transactions s ON c.customer_id = s.customer_id
WHERE s.deal_stage = 'Closed Won'
GROUP BY c.region
ORDER BY total_revenue DESC;
"""

# Support Ticket Analysis Queries

OPEN_CRITICAL_TICKETS = """
-- Open and critical support tickets
SELECT
    st.ticket_id,
    c.company_name,
    p.product_name,
    st.priority,
    st.category,
    st.status,
    st.ticket_date,
    CURRENT_DATE - st.ticket_date as days_open,
    e.first_name || ' ' || e.last_name as assigned_to
FROM support_tickets st
JOIN customers c ON st.customer_id = c.customer_id
JOIN products p ON st.product_id = p.product_id
LEFT JOIN employees e ON st.assigned_to = e.employee_id
WHERE st.status IN ('Open', 'In Progress')
    AND st.priority IN ('High', 'Critical')
ORDER BY
    CASE st.priority
        WHEN 'Critical' THEN 1
        WHEN 'High' THEN 2
        ELSE 3
    END,
    st.ticket_date;
"""

SUPPORT_METRICS_BY_PRIORITY = """
-- Support ticket metrics by priority
SELECT
    priority,
    COUNT(*) as total_tickets,
    AVG(resolution_time_hours) as avg_resolution_hours,
    AVG(customer_satisfaction) as avg_satisfaction,
    COUNT(CASE WHEN status IN ('Resolved', 'Closed') THEN 1 END) as resolved_count,
    COUNT(CASE WHEN status IN ('Open', 'In Progress') THEN 1 END) as open_count
FROM support_tickets
GROUP BY priority
ORDER BY
    CASE priority
        WHEN 'Critical' THEN 1
        WHEN 'High' THEN 2
        WHEN 'Medium' THEN 3
        WHEN 'Low' THEN 4
    END;
"""

# Sales Rep Performance Queries

TOP_SALES_REPS = """
-- Top performing sales reps
SELECT
    e.employee_id,
    e.first_name || ' ' || e.last_name as sales_rep,
    e.region,
    COUNT(s.transaction_id) as deals_closed,
    SUM(s.total_amount) as total_revenue,
    AVG(s.total_amount) as avg_deal_size,
    e.annual_quota,
    (SUM(s.total_amount) / NULLIF(e.annual_quota, 0) * 100) as quota_attainment_pct
FROM employees e
LEFT JOIN sales_transactions s ON e.employee_id = s.sales_rep_id
WHERE e.role IN ('Sales Rep', 'Account Manager')
    AND s.deal_stage = 'Closed Won'
    AND e.employment_status = 'Active'
GROUP BY e.employee_id, e.first_name, e.last_name, e.region, e.annual_quota
ORDER BY total_revenue DESC
LIMIT {limit};
"""

# Project Analysis Queries

PROJECT_STATUS_SUMMARY = """
-- Project status and performance summary
SELECT
    project_status,
    COUNT(*) as project_count,
    SUM(project_value) as total_value,
    AVG(project_value) as avg_value,
    AVG(CASE WHEN actual_hours IS NOT NULL THEN actual_hours::float / NULLIF(estimated_hours, 0) END) as avg_hours_ratio,
    AVG(customer_satisfaction_score) as avg_satisfaction
FROM projects
GROUP BY project_status
ORDER BY
    CASE project_status
        WHEN 'In Progress' THEN 1
        WHEN 'Planning' THEN 2
        WHEN 'Completed' THEN 3
        WHEN 'On Hold' THEN 4
        WHEN 'Cancelled' THEN 5
    END;
"""


# Query templates for dynamic use
QUERY_TEMPLATES = {
    "quarterly_revenue": QUARTERLY_REVENUE_COMPARISON,
    "monthly_trend": MONTHLY_REVENUE_TREND,
    "top_customers": TOP_CUSTOMERS_BY_REVENUE,
    "at_risk_customers": AT_RISK_CUSTOMERS,
    "product_performance": PRODUCT_PERFORMANCE_BY_CATEGORY,
    "regional_performance": REGIONAL_PERFORMANCE,
    "open_critical_tickets": OPEN_CRITICAL_TICKETS,
    "support_metrics": SUPPORT_METRICS_BY_PRIORITY,
    "top_sales_reps": TOP_SALES_REPS,
    "project_summary": PROJECT_STATUS_SUMMARY,
}

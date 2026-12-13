# E-Commerce Database Integrity Validation

A comprehensive database integrity and SQL testing portfolio project. This repository validates backend data consistency for an open-source e-commerce platform using realistic database implementations. It features UI-to-DB test cases, automated Python data generation (including injected defects like orphaned records), and a 15+ query SQL library to uncover referential integrity risks.

## 🚀 Overview

- **Goal:** Validate backend data consistency for an e-commerce platform.
- **Tech Stack:** MySQL (Docker), Python (Faker), SQL (DBeaver/MySQL Workbench).
- **Execution Plan:** 14-day timeline condensed into automated execution scripts.
- **Metrics:** Executed 30+ DB validation scenarios, isolated 15+ data consistency defects using advanced SQL Queries.

## 📊 QA Portfolio Highlights

| Metric | Project Significance |
| --- | --- |
| **Test Cases Executed** | 30+ mapping UI actions strictly to Backend states. |
| **Defects Found** | 15+ complex backend defects (orphaned orders, concurrent data overwrites). |
| **SQL Queries Written** | 15+ advanced queries using JOINs, Aggregations, EXPLAIN ANALYZE. |
| **Environments** | MySQL 8.0 (Docker) + Python Faker Seeder |
| **Evidence Format** | Query outputs, EXPLAIN plans, Database Diff schemas. |

## 🔍 Key QA & SQL Integrity Findings

- **Data Integrity Discovery**: "I found a silent failure where the UI showed 'Order Confirmed' but the payment table never recorded the transaction. I wrote a JOIN query to find over 40 similar orphaned orders globally."
- **Test Data Strategy**: "I utilized Python with Faker + boundary values to simulate 500+ orders, deliberately injecting bad data like failed payments, concurrent cart edits, and corrupted timestamps to test my constraints."
- **Performance Optimization**: "By analyzing an `EXPLAIN` query plan on a major checkout flow, I identified a table scan missing an index that was causing 2-second checkout delays under load."
- **Root Cause Validation**: "How do I verify data consistency without UI access? By mapping API response objects directly against the Database state via constraints, transaction logs, and referential JOINs."

## 📁 Repository Structure

```
├── db/
│   └── init_schema.sql             # MySQL Database Creation Script
├── docs/
│   └── Data_Dictionary_and_ERD.md  # Schema definitions
├── reports/
│   └── Defect_Report.md            # Detailed findings from bugs found via SQL
├── scripts/
│   ├── generate_data.py            # Python Faker script to inject DB records + defects
│   └── requirements.txt            # Python dependencies
├── sql/
│   ├── 01_integrity_checks.sql     # 15+ queries detecting bad data
│   └── 02_performance_analysis.sql # Queries utilizing EXPLAIN for slow query detection
├── test_cases/
│   └── UI_DB_Validation_Cases.csv  # 15 Test cases mapping Frontend to SQL outputs
├── docker-compose.yml              # Local database setup
└── README.md                       # This file
```

## 🛠️ Getting Started (Local Setup)

1. **Start the Database:**
   ```bash
   docker-compose up -d
   ```
2. **Install Python Tools:**
   ```bash
   cd scripts
   pip install -r requirements.txt
   ```
3. **Generate Test Data (and Defects!):**
   ```bash
   python generate_data.py
   ```
4. **Run SQL Checks!**
   Open your SQL IDE (DBeaver, MySQL Workbench) and execute the scripts located in `./sql` to discover the injected defects.

## 🧩 QA Best Practices Followed
- **Traceability:** Every bug links to a test case ID.
- **Reproducibility:** Consistent data seeding through deterministic DB schema initialization.
- **Severity vs Priority:** Distinct separation of impact across different data breaches.
---

## 👤 Author & Connect

**Ravi Kumar** — AI / ML Engineer & Data Analyst  
- **GitHub:** [@Ravisudo](https://github.com/Ravisudo)
- **LinkedIn:** [linkedin.com/in/ravi-kumar-1217b8321](https://www.linkedin.com/in/ravi-kumar-1217b8321/)
- **Email:** raviyadav96440@gmail.com

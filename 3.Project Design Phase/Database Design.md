# Database Design

---

# Overview

The FinRelief AI platform uses SQLite as its relational database to securely store borrower information, loan details, financial health records, AI-generated recommendations, and negotiation letters.

The database is designed using SQLAlchemy ORM to ensure scalability, maintainability, and efficient data retrieval.

---

# Database Tables

## Users

| Field | Type | Description |
|--------|------|-------------|
| id | Integer | Primary Key |
| name | String | Full Name |
| email | String | Unique Email |
| password | String | Encrypted Password |

---

## Borrowers

| Field | Type | Description |
|--------|------|-------------|
| id | Integer | Primary Key |
| full_name | String | Borrower Name |
| phone | String | Contact Number |
| income | Float | Monthly Income |

---

## Loans

| Field | Type | Description |
|--------|------|-------------|
| id | Integer | Primary Key |
| borrower_id | Integer | Foreign Key |
| loan_type | String | Personal/Home/Education |
| amount | Float | Loan Amount |
| interest_rate | Float | Interest Percentage |
| tenure | Integer | Loan Duration |
| emi | Float | Monthly EMI |
| outstanding | Float | Remaining Balance |

---

## Financial Health

| Field | Type | Description |
|--------|------|-------------|
| id | Integer | Primary Key |
| borrower_id | Integer | Foreign Key |
| monthly_income | Float | Monthly Income |
| monthly_expenses | Float | Monthly Expenses |
| health_score | Float | Financial Health Score |

---

## AI Recommendations

| Field | Type | Description |
|--------|------|-------------|
| id | Integer | Primary Key |
| borrower_id | Integer | Foreign Key |
| recommendation | Text | AI Settlement Advice |
| created_at | DateTime | Generated Date |

---

# Relationships

- One User → Many Borrowers
- One Borrower → Many Loans
- One Borrower → One Financial Health Record
- One Borrower → Many AI Recommendations

---

# Advantages

- Efficient Data Storage
- Fast Retrieval
- Secure Relationships
- Easy Maintenance
# System Architecture

---

# Architecture Overview

FinRelief AI follows a three-tier architecture consisting of Presentation Layer, Business Logic Layer, and Database Layer.

---

```text
+-------------------------+
|      Frontend           |
| React + TypeScript      |
+------------+------------+
             |
             |
+------------v------------+
|      FastAPI Backend    |
| Authentication          |
| Borrowers               |
| Loans                   |
| Financial Health        |
| AI Services             |
+------------+------------+
             |
      +------+------+
      |             |
+-----v-----+ +-----v------+
| SQLite DB | | Gemini API |
+-----------+ +------------+
```

---

# Components

### Frontend

- React
- TypeScript
- Tailwind CSS

### Backend

- FastAPI
- SQLAlchemy ORM
- REST API

### AI Layer

- Google Gemini API
- Prompt Engineering

### Database

- SQLite
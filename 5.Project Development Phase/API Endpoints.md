# API Endpoints

---

# Overview

The backend exposes RESTful APIs developed using FastAPI for managing authentication, borrowers, loans, financial health analysis, and AI-powered recommendations.

---

# Authentication APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /register | Register a new user |
| POST | /login | User Login |

---

# Borrower APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /borrowers | Get all borrowers |
| POST | /borrowers | Add borrower |
| PUT | /borrowers/{id} | Update borrower |
| DELETE | /borrowers/{id} | Delete borrower |

---

# Loan APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /loans | Get all loans |
| POST | /loans | Add loan |
| PUT | /loans/{id} | Update loan |
| DELETE | /loans/{id} | Delete loan |

---

# Financial APIs

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /financial/health | Analyze financial health |
| POST | /negotiation/generate | Generate AI negotiation letter |

---

# Conclusion

These APIs provide secure communication between the frontend, backend, database, and AI services.
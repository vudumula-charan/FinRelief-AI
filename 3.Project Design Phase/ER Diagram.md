# ER Diagram

---

# Overview

The Entity Relationship Diagram (ERD) represents the relationships between the major entities used in the FinRelief AI platform.

---

## Entities

- User
- Borrower
- Loan
- Financial Health
- AI Recommendation

---

## Relationship

```text
User
 │
 │ 1
 │
 ├───────────────∞ Borrower
                     │
                     ├────────────∞ Loan
                     │
                     ├────────────1 Financial Health
                     │
                     └────────────∞ AI Recommendation
```

---

# Description

- A user can manage multiple borrowers.
- A borrower can have multiple loans.
- Every borrower has one financial health profile.
- AI generates multiple recommendations for each borrower.

---

# Benefits

- Eliminates redundancy
- Improves database consistency
- Maintains data integrity
- Simplifies database queries
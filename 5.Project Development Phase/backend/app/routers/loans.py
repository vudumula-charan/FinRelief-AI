import math
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Loan, Borrower, User
from app.schemas import (
    LoanCreate, LoanUpdate, LoanResponse, LoanListResponse,
)
from app.auth import get_current_user, create_audit_log

router = APIRouter(prefix="/api/loans", tags=["Loans"])


def verify_borrower_ownership(borrower_id: int, user_id: int, db: Session) -> Borrower:
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.user_id == user_id,
    ).first()
    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")
    return borrower


@router.get("", response_model=LoanListResponse)
def list_loans(
    borrower_id: int = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query(None),
    status_filter: str = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Loan).join(Borrower).filter(Borrower.user_id == current_user.id)

    if borrower_id:
        query = query.filter(Loan.borrower_id == borrower_id)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Loan.loan_name.ilike(search_term),
                Loan.lender_name.ilike(search_term),
            )
        )

    if status_filter:
        query = query.filter(Loan.status == status_filter)

    total = query.count()
    pages = math.ceil(total / per_page) if total > 0 else 1
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return LoanListResponse(
        items=[LoanResponse.model_validate(loan) for loan in items],
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/{loan_id}", response_model=LoanResponse)
def get_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = db.query(Loan).join(Borrower).filter(
        Loan.id == loan_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    return LoanResponse.model_validate(loan)


@router.post("", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
def create_loan(
    data: LoanCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    verify_borrower_ownership(data.borrower_id, current_user.id, db)

    loan = Loan(
        borrower_id=data.borrower_id,
        loan_name=data.loan_name,
        lender_name=data.lender_name,
        loan_type=data.loan_type,
        principal_amount=data.principal_amount,
        outstanding_amount=data.outstanding_amount,
        interest_rate=data.interest_rate,
        emi_amount=data.emi_amount,
        tenure_months=data.tenure_months,
        overdue_months=data.overdue_months,
        status=data.status,
        start_date=data.start_date,
        end_date=data.end_date,
        account_number=data.account_number,
        notes=data.notes,
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)

    create_audit_log(
        db, current_user.id, "CREATE", "loan", loan.id,
        f"Loan '{loan.loan_name}' created for borrower {data.borrower_id}",
    )
    db.commit()

    return LoanResponse.model_validate(loan)


@router.put("/{loan_id}", response_model=LoanResponse)
def update_loan(
    loan_id: int,
    data: LoanUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = db.query(Loan).join(Borrower).filter(
        Loan.id == loan_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(loan, field, value)

    db.commit()
    db.refresh(loan)

    create_audit_log(
        db, current_user.id, "UPDATE", "loan", loan.id,
        f"Loan '{loan.loan_name}' updated",
    )
    db.commit()

    return LoanResponse.model_validate(loan)


@router.delete("/{loan_id}")
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    loan = db.query(Loan).join(Borrower).filter(
        Loan.id == loan_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not loan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Loan not found")

    loan_name = loan.loan_name
    db.delete(loan)
    db.commit()

    create_audit_log(
        db, current_user.id, "DELETE", "loan", loan_id,
        f"Loan '{loan_name}' deleted",
    )
    db.commit()

    return {"message": "Loan deleted successfully"}

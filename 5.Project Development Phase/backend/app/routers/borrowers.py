import math
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Borrower, User
from app.schemas import (
    BorrowerCreate, BorrowerUpdate, BorrowerResponse, BorrowerListResponse,
)
from app.auth import get_current_user, create_audit_log

router = APIRouter(prefix="/api/borrowers", tags=["Borrowers"])


@router.get("", response_model=BorrowerListResponse)
def list_borrowers(
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Borrower).filter(Borrower.user_id == current_user.id)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                Borrower.first_name.ilike(search_term),
                Borrower.last_name.ilike(search_term),
                Borrower.email.ilike(search_term),
                Borrower.phone.ilike(search_term),
            )
        )

    total = query.count()
    pages = math.ceil(total / per_page) if total > 0 else 1
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    response_items = []
    for b in items:
        total_outstanding = sum(loan.outstanding_amount for loan in b.loans)
        item = BorrowerResponse(
            id=b.id,
            user_id=b.user_id,
            first_name=b.first_name,
            last_name=b.last_name,
            email=b.email,
            phone=b.phone,
            date_of_birth=b.date_of_birth,
            address=b.address,
            city=b.city,
            state=b.state,
            zip_code=b.zip_code,
            monthly_income=b.monthly_income,
            employment_status=b.employment_status,
            employer_name=b.employer_name,
            credit_score=b.credit_score,
            created_at=b.created_at,
            updated_at=b.updated_at,
            loan_count=len(b.loans),
            total_outstanding=total_outstanding,
        )
        response_items.append(item)

    return BorrowerListResponse(
        items=response_items,
        total=total,
        page=page,
        per_page=per_page,
        pages=pages,
    )


@router.get("/{borrower_id}", response_model=BorrowerResponse)
def get_borrower(
    borrower_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    total_outstanding = sum(loan.outstanding_amount for loan in borrower.loans)

    return BorrowerResponse(
        id=borrower.id,
        user_id=borrower.user_id,
        first_name=borrower.first_name,
        last_name=borrower.last_name,
        email=borrower.email,
        phone=borrower.phone,
        date_of_birth=borrower.date_of_birth,
        address=borrower.address,
        city=borrower.city,
        state=borrower.state,
        zip_code=borrower.zip_code,
        monthly_income=borrower.monthly_income,
        employment_status=borrower.employment_status,
        employer_name=borrower.employer_name,
        credit_score=borrower.credit_score,
        created_at=borrower.created_at,
        updated_at=borrower.updated_at,
        loan_count=len(borrower.loans),
        total_outstanding=total_outstanding,
    )


@router.post("", response_model=BorrowerResponse, status_code=status.HTTP_201_CREATED)
def create_borrower(
    data: BorrowerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = Borrower(
        user_id=current_user.id,
        first_name=data.first_name,
        last_name=data.last_name,
        email=data.email,
        phone=data.phone,
        date_of_birth=data.date_of_birth,
        address=data.address,
        city=data.city,
        state=data.state,
        zip_code=data.zip_code,
        monthly_income=data.monthly_income,
        employment_status=data.employment_status,
        employer_name=data.employer_name,
        credit_score=data.credit_score,
    )
    db.add(borrower)
    db.commit()
    db.refresh(borrower)

    create_audit_log(db, current_user.id, "CREATE", "borrower", borrower.id, f"Borrower {borrower.first_name} {borrower.last_name} created")
    db.commit()

    return BorrowerResponse(
        id=borrower.id,
        user_id=borrower.user_id,
        first_name=borrower.first_name,
        last_name=borrower.last_name,
        email=borrower.email,
        phone=borrower.phone,
        date_of_birth=borrower.date_of_birth,
        address=borrower.address,
        city=borrower.city,
        state=borrower.state,
        zip_code=borrower.zip_code,
        monthly_income=borrower.monthly_income,
        employment_status=borrower.employment_status,
        employer_name=borrower.employer_name,
        credit_score=borrower.credit_score,
        created_at=borrower.created_at,
        updated_at=borrower.updated_at,
        loan_count=0,
        total_outstanding=0.0,
    )


@router.put("/{borrower_id}", response_model=BorrowerResponse)
def update_borrower(
    borrower_id: int,
    data: BorrowerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(borrower, field, value)

    db.commit()
    db.refresh(borrower)

    create_audit_log(db, current_user.id, "UPDATE", "borrower", borrower.id, f"Borrower {borrower.id} updated")
    db.commit()

    total_outstanding = sum(loan.outstanding_amount for loan in borrower.loans)

    return BorrowerResponse(
        id=borrower.id,
        user_id=borrower.user_id,
        first_name=borrower.first_name,
        last_name=borrower.last_name,
        email=borrower.email,
        phone=borrower.phone,
        date_of_birth=borrower.date_of_birth,
        address=borrower.address,
        city=borrower.city,
        state=borrower.state,
        zip_code=borrower.zip_code,
        monthly_income=borrower.monthly_income,
        employment_status=borrower.employment_status,
        employer_name=borrower.employer_name,
        credit_score=borrower.credit_score,
        created_at=borrower.created_at,
        updated_at=borrower.updated_at,
        loan_count=len(borrower.loans),
        total_outstanding=total_outstanding,
    )


@router.delete("/{borrower_id}")
def delete_borrower(
    borrower_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    borrower_name = f"{borrower.first_name} {borrower.last_name}"
    db.delete(borrower)
    db.commit()

    create_audit_log(db, current_user.id, "DELETE", "borrower", borrower_id, f"Borrower {borrower_name} deleted")
    db.commit()

    return {"message": "Borrower deleted successfully"}

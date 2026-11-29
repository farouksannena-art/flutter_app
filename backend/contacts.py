from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/contacts", tags=["Contacts"])


def get_own_contact(db: Session, contact_id: int, user: models.User) -> models.Contact:
    """Returns the contact only if it belongs to the logged-in user."""
    contact = (
        db.query(models.Contact)
        .filter(models.Contact.id == contact_id, models.Contact.owner_id == user.id)
        .first()
    )
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return contact


@router.get("", response_model=List[schemas.ContactOut])
def list_contacts(
    search: Optional[str] = Query(default=None, max_length=100),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    query = db.query(models.Contact).filter(models.Contact.owner_id == current_user.id)
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                models.Contact.name.ilike(pattern),
                models.Contact.phone.ilike(pattern),
                models.Contact.email.ilike(pattern),
            )
        )
    return query.order_by(models.Contact.name.collate("NOCASE")).all()


@router.post("", response_model=schemas.ContactOut, status_code=status.HTTP_201_CREATED)
def create_contact(
    data: schemas.ContactCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    contact = models.Contact(
        name=data.name,
        phone=data.phone,
        email=data.email,
        owner_id=current_user.id,
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


@router.get("/{contact_id}", response_model=schemas.ContactOut)
def get_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_own_contact(db, contact_id, current_user)


@router.put("/{contact_id}", response_model=schemas.ContactOut)
def update_contact(
    contact_id: int,
    data: schemas.ContactUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    contact = get_own_contact(db, contact_id, current_user)
    contact.name = data.name
    contact.phone = data.phone
    contact.email = data.email
    db.commit()
    db.refresh(contact)
    return contact


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact(
    contact_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    contact = get_own_contact(db, contact_id, current_user)
    db.delete(contact)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

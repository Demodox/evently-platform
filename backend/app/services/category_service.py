
from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.category import Category


def list_categories(db: Session):
    stmt = select(Category).order_by(Category.name)
    return list(db.scalars(stmt))


def create_category(db: Session, data):
    name = data.name.strip()

    existing = db.scalar(
        select(Category).where(
            func.lower(Category.name) == name.lower()
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Category already exists"
        )

    category = Category(name=name)

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


def delete_category(db: Session, category_id: int):
    category = db.get(Category, category_id)

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    if category.events:
        raise HTTPException(
            status_code=409,
            detail="Cannot delete a category used by existing events"
        )

    db.delete(category)
    db.commit()

"""Items CRUD endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.item import Item
from app.schemas.item import ItemCreate, ItemResponse, ItemUpdate

router = APIRouter()


@router.post("", response_model=ItemResponse, status_code=201)
def create_item(item: ItemCreate, db: Session = Depends(get_db)) -> Item:
    """Create a new item."""
    obj = Item(title=item.title, description=item.description)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


@router.get("", response_model=list[ItemResponse])
def list_items(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> list[Item]:
    """List items with pagination."""
    return db.query(Item).order_by(Item.id).offset(offset).limit(limit).all()


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)) -> Item:
    """Get item by id."""
    obj = db.get(Item, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return obj


@router.patch("/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: int,
    payload: ItemUpdate,
    db: Session = Depends(get_db),
) -> Item:
    """Update item by id."""
    obj = db.get(Item, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item not found")
    if payload.title is not None:
        obj.title = payload.title
    if payload.description is not None:
        obj.description = payload.description
    db.commit()
    db.refresh(obj)
    return obj


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db)) -> None:
    """Delete item by id."""
    obj = db.get(Item, item_id)
    if obj is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(obj)
    db.commit()

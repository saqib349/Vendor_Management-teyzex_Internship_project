from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from database.session import get_db
from models import models
import schemas
from uuid import UUID
from utils import log_activity

router = APIRouter()

@router.post("/", response_model=schemas.Vendor)
def create_vendor(vendor: schemas.VendorCreate, db: Session = Depends(get_db)):
    db_vendor = db.query(models.Vendor).filter(models.Vendor.email == vendor.email).first()
    if db_vendor:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    new_vendor = models.Vendor(**vendor.dict())
    db.add(new_vendor)
    log_activity(db, "CREATED", "VENDOR", str(new_vendor.id), f"Added new vendor: {new_vendor.name} ({new_vendor.company_name})")
    db.commit()
    db.refresh(new_vendor)
    return new_vendor

@router.get("/", response_model=List[schemas.Vendor])
def read_vendors(
    skip: int = 0, 
    limit: int = 100, 
    search: str = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Vendor)
    if search:
        query = query.filter(
            (models.Vendor.name.ilike(f"%{search}%")) | 
            (models.Vendor.company_name.ilike(f"%{search}%")) |
            (models.Vendor.email.ilike(f"%{search}%"))
        )
    return query.offset(skip).limit(limit).all()

@router.get("/{vendor_id}", response_model=schemas.Vendor)
def read_vendor(vendor_id: UUID, db: Session = Depends(get_db)):
    vendor = db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor

@router.put("/{vendor_id}", response_model=schemas.Vendor)
def update_vendor(vendor_id: UUID, vendor_update: schemas.VendorUpdate, db: Session = Depends(get_db)):
    db_vendor = db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()
    if not db_vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    update_data = vendor_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_vendor, key, value)
    
    log_activity(db, "UPDATED", "VENDOR", str(db_vendor.id), f"Updated vendor information for {db_vendor.name}")
    
    db.commit()
    db.refresh(db_vendor)
    return db_vendor

@router.delete("/{vendor_id}")
def delete_vendor(vendor_id: UUID, db: Session = Depends(get_db)):
    db_vendor = db.query(models.Vendor).filter(models.Vendor.id == vendor_id).first()
    if not db_vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    name = db_vendor.name
    log_activity(db, "DELETED", "VENDOR", str(db_vendor.id), f"Removed vendor: {name}")
    db.delete(db_vendor)
    db.commit()
    return {"message": "Vendor deleted successfully"}

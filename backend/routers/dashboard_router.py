from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database.session import get_db
from models import models
import schemas

router = APIRouter()

@router.get("/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    total_vendors = db.query(models.Vendor).count()
    
    # Active = Approved (or maybe anything not rejected? Let's say Approved)
    # Actually, let's follow the requirements strictly or logically
    # Dashboard: Total Vendors, Active Quotations, Pending Quotations, Approved Quotations
    
    pending_count = db.query(models.Quotation).filter(models.Quotation.status == models.QuotationStatus.PENDING).count()
    approved_count = db.query(models.Quotation).filter(models.Quotation.status == models.QuotationStatus.APPROVED).count()
    
    # Let's define Active as Pending + Approved
    active_count = pending_count + approved_count
    
    return {
        "total_vendors": total_vendors,
        "active_quotations": active_count,
        "pending_quotations": pending_count,
        "approved_quotations": approved_count
    }

@router.get("/recent-activities")
def get_recent_activities(limit: int = 10, db: Session = Depends(get_db)):
    logs = db.query(models.ActivityLog).order_by(models.ActivityLog.timestamp.desc()).limit(limit).all()
    
    return [
        {
            "type": log.entity_type.lower() + "_" + log.action.lower(),
            "message": log.message,
            "timestamp": log.timestamp
        } for log in logs
    ]

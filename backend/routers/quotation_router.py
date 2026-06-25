from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from database.session import get_db
from models import models
import schemas
from uuid import UUID
from datetime import datetime
from utils import log_activity
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io
from fastapi.responses import StreamingResponse

router = APIRouter()

@router.get("/titles")
def get_quotation_titles(db: Session = Depends(get_db)):
    # Get unique titles for comparison dropdown, filtering out nulls
    titles = db.query(models.Quotation.title).filter(models.Quotation.title != None).distinct().all()
    return [t[0] for t in titles]

@router.get("/compare/summary")
def compare_quotations(title: Optional[str] = Query(None), db: Session = Depends(get_db)):
    if not title:
        return {"message": "Please provide a quotation title to compare", "all_quotations": []}
        
    results = db.query(
        models.Quotation,
        models.Vendor.name.label("vendor_name"),
        models.Vendor.company_name.label("company_name")
    ).join(
        models.Vendor, models.Quotation.vendor_id == models.Vendor.id
    ).filter(
        models.Quotation.title == title
    ).all()
    
    if not results:
        return {"message": f"No quotations found for title: {title}", "all_quotations": []}
    
    quotations_with_names = []
    for q, v_name, c_name in results:
        q_dict = {
            "id": str(q.id),
            "title": q.title,
            "amount": float(q.amount) if q.amount is not None else None,
            "status": q.status,
            "vendor_id": str(q.vendor_id),
            "vendor_name": v_name,
            "company_name": c_name,
            "vendor_reference": q.vendor_reference
        }
        quotations_with_names.append(q_dict)

    sorted_quotes = sorted([q for q in quotations_with_names if q["amount"] is not None], key=lambda x: x["amount"])
    
    return {
        "title": title,
        "total_responses": len(quotations_with_names),
        "most_cost_effective": sorted_quotes[0] if sorted_quotes else None,
        "all_quotations": quotations_with_names
    }

@router.get("/export/{title}")
def export_quotations_pdf(title: str, db: Session = Depends(get_db)):
    # Fetch data for the PDF
    results = db.query(
        models.Quotation,
        models.Vendor.name.label("vendor_name"),
        models.Vendor.company_name.label("company_name")
    ).join(
        models.Vendor, models.Quotation.vendor_id == models.Vendor.id
    ).filter(
        models.Quotation.title == title
    ).all()
    
    if not results:
        raise HTTPException(status_code=404, detail="No quotations found for this title")

    # Create PDF in memory
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    p.setFont("Helvetica-Bold", 20)
    p.drawString(100, height - 50, f"Quotation Comparison: {title}")
    
    # Date
    p.setFont("Helvetica", 10)
    p.drawString(100, height - 70, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    y = height - 110
    
    # Table Header
    p.setFont("Helvetica-Bold", 12)
    p.drawString(100, y, "Vendor Name")
    p.drawString(250, y, "Company")
    p.drawString(450, y, "Amount")
    p.line(100, y - 5, 550, y - 5)
    
    y -= 25
    p.setFont("Helvetica", 10)
    
    sorted_results = sorted(results, key=lambda x: x[0].amount if x[0].amount is not None else float('inf'))
    
    for q, v_name, c_name in sorted_results:
        if y < 100: # New page
            p.showPage()
            y = height - 50
            p.setFont("Helvetica-Bold", 12)
            p.drawString(100, y, "Vendor Name")
            p.drawString(250, y, "Company")
            p.drawString(450, y, "Amount")
            y -= 25
            p.setFont("Helvetica", 10)

        p.drawString(100, y, v_name)
        p.drawString(250, y, c_name)
        p.drawString(450, y, f"${q.amount:,.2f}" if q.amount is not None else "N/A")
        y -= 20

    p.showPage()
    p.save()
    
    buffer.seek(0)
    return StreamingResponse(buffer, media_type='application/pdf', headers={
        "Content-Disposition": f"attachment; filename=quotation_comparison_{title.replace(' ', '_')}.pdf"
    })

# Moved to bottom for organization in previous turn

@router.get("/", response_model=List[schemas.Quotation])
def read_quotations(
    skip: int = 0, 
    limit: int = 100, 
    status: Optional[str] = Query(None),
    vendor_id: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Quotation)
    
    if status and status.strip():
        try:
            # Handle status as enum
            status_enum = models.QuotationStatus(status)
            query = query.filter(models.Quotation.status == status_enum)
        except ValueError:
            # If invalid status is provided, we can either ignore it or return error.
            # In this context, ignoring (showing all) might be safer for UX if it's just an empty/weird string.
            pass
            
    if vendor_id and vendor_id.strip():
        try:
            # Handle vendor_id as UUID
            v_id = UUID(vendor_id)
            query = query.filter(models.Quotation.vendor_id == v_id)
        except (ValueError, AttributeError):
            pass
    
    return query.offset(skip).limit(limit).all()

@router.get("/{quotation_id}", response_model=schemas.Quotation)
def read_quotation(quotation_id: UUID, db: Session = Depends(get_db)):
    quotation = db.query(models.Quotation).filter(models.Quotation.id == quotation_id).first()
    if not quotation:
        raise HTTPException(status_code=404, detail="Quotation not found")
    return quotation

@router.put("/{quotation_id}", response_model=schemas.Quotation)
def update_quotation(quotation_id: UUID, quotation_update: schemas.QuotationUpdate, db: Session = Depends(get_db)):
    db_quotation = db.query(models.Quotation).filter(models.Quotation.id == quotation_id).first()
    if not db_quotation:
        raise HTTPException(status_code=404, detail="Quotation not found")
    
    update_data = quotation_update.dict(exclude_unset=True)
    
    # Special handling for submission_date if status changes to APPROVED or if explicitly set
    if "status" in update_data and update_data["status"] == models.QuotationStatus.APPROVED:
        if not db_quotation.submission_date:
             db_quotation.submission_date = datetime.utcnow()
    
    for key, value in update_data.items():
        setattr(db_quotation, key, value)
    
    log_activity(db, "UPDATED", "QUOTATION", str(db_quotation.id), f"Updated quotation '{db_quotation.title}'")
    
    db.commit()
    db.refresh(db_quotation)
    return db_quotation

@router.delete("/{quotation_id}")
def delete_quotation(quotation_id: UUID, db: Session = Depends(get_db)):
    db_quotation = db.query(models.Quotation).filter(models.Quotation.id == quotation_id).first()
    if not db_quotation:
        raise HTTPException(status_code=404, detail="Quotation not found")
    
    title = db_quotation.title
    log_activity(db, "DELETED", "QUOTATION", str(db_quotation.id), f"Deleted quotation '{title}'")
    
    db.delete(db_quotation)
    db.commit()
    return {"message": "Quotation deleted successfully"}

@router.post("/", response_model=schemas.Quotation)
def create_quotation(quotation: schemas.QuotationCreate, db: Session = Depends(get_db)):
    vendor = db.query(models.Vendor).filter(models.Vendor.id == quotation.vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    
    new_quotation = models.Quotation(**quotation.dict())
    db.add(new_quotation)
    log_activity(db, "CREATED", "QUOTATION", str(new_quotation.id), f"Created quotation '{new_quotation.title}' for {vendor.name}")
    db.commit()
    db.refresh(new_quotation)
    return new_quotation

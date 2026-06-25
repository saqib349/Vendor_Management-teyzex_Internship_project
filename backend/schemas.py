from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from decimal import Decimal
from models.models import QuotationStatus

# Vendor Schemas
class VendorBase(BaseModel):
    name: str
    company_name: str
    email: EmailStr
    phone: str
    address: str

class VendorCreate(VendorBase):
    pass

class VendorUpdate(BaseModel):
    name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class Vendor(VendorBase):
    id: UUID
    created_at: datetime

    class Config:
        from_attributes = True

# Quotation Schemas
class QuotationBase(BaseModel):
    title: str
    description: Optional[str] = None
    vendor_id: UUID
    vendor_reference: Optional[str] = None
    amount: Optional[Decimal] = None
    status: QuotationStatus = QuotationStatus.PENDING

class QuotationCreate(QuotationBase):
    pass

class QuotationUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    vendor_id: Optional[UUID] = None
    vendor_reference: Optional[str] = None
    amount: Optional[Decimal] = None
    status: Optional[QuotationStatus] = None
    submission_date: Optional[datetime] = None

class Quotation(QuotationBase):
    id: UUID
    submission_date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

# Summary/Dashboard Schemas
class DashboardStats(BaseModel):
    total_vendors: int
    active_quotations: int
    pending_quotations: int
    approved_quotations: int

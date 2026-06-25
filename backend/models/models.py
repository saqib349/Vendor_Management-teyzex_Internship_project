from sqlalchemy import Column, String, Text, DateTime, DECIMAL, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
import uuid
import datetime
from database.session import Base
import enum

class QuotationStatus(str, enum.Enum):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="admin")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class ActivityLog(Base):
    __tablename__ = "activity_logs"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    action = Column(String, nullable=False) # e.g. "CREATED", "UPDATED", "DELETED"
    entity_type = Column(String, nullable=False) # e.g. "VENDOR", "QUOTATION"
    entity_id = Column(String, nullable=True)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    company_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Quotation(Base):
    __tablename__ = "quotations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    vendor_id = Column(UUID(as_uuid=True), ForeignKey("vendors.id"), nullable=False)
    vendor_reference = Column(String, nullable=True)
    amount = Column(DECIMAL(10, 2), nullable=True) # Amount might be added later by vendor
    submission_date = Column(DateTime, default=None)
    status = Column(Enum(QuotationStatus), default=QuotationStatus.PENDING)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

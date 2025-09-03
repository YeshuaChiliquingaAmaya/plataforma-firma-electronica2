import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, BYTEA
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

# CAMBIO: De '.database' a 'database'
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    documents = relationship("Document", back_populates="owner")

class Document(Base):
    __tablename__ = "documents"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    original_filename = Column(String, nullable=False)
    storage_path_original = Column(String, nullable=False)
    storage_path_signed = Column(String, nullable=True)
    status = Column(String, default="PENDING_SIGNATURE", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    owner = relationship("User", back_populates="documents")
    signature = relationship("Signature", back_populates="document", uselist=False)

class Signature(Base):
    __tablename__ = "signatures"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    algorithm = Column(String, nullable=False)
    signature_value = Column(BYTEA, nullable=False)
    certificate_info = Column(String, nullable=True)
    signed_at = Column(DateTime(timezone=True), server_default=func.now())
    document = relationship("Document", back_populates="signature")
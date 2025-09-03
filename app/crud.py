from sqlalchemy.orm import Session
from sqlalchemy import update
import models
import schemas
import uuid

# --- Funciones CRUD para Usuarios ---

def get_user(db: Session, user_id: uuid.UUID):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(email=user.email, name=user.name)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# --- Funciones CRUD para Documentos ---

def get_document(db: Session, document_id: uuid.UUID):
    return db.query(models.Document).filter(models.Document.id == document_id).first()

def create_document_for_user(db: Session, user_id: uuid.UUID, filename: str, storage_path: str, document_id: uuid.UUID):
    db_document = models.Document(
        id=document_id, # Usamos el ID pre-generado
        user_id=user_id,
        original_filename=filename,
        storage_path_original=storage_path
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)
    return db_document

def update_document_status(db: Session, document_id: uuid.UUID, status: str):
    stmt = update(models.Document).where(models.Document.id == document_id).values(status=status)
    db.execute(stmt)
    db.commit()

# --- Funciones CRUD para Firmas ---

def create_signature_for_document(db: Session, document_id: uuid.UUID, signature_bytes: bytes):
    db_signature = models.Signature(
        document_id=document_id,
        algorithm="SHA256withRSA",
        signature_value=signature_bytes
    )
    db.add(db_signature)
    db.commit()
    db.refresh(db_signature)
    return db_signature

def get_documents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Document).offset(skip).limit(limit).all()
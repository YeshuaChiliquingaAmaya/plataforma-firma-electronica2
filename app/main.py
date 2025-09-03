import uuid
import hashlib
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
# ¡NUEVA IMPORTACIÓN!
from fastapi.middleware.cors import CORSMiddleware

import crud
import models
import schemas
import s3_client
import crypto_client
from database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)
s3_client.create_bucket_if_not_exists()

app = FastAPI(title="Servicio de Firma Digital")

# === NUEVA SECCIÓN: CONFIGURACIÓN DE CORS ===
# Le decimos a nuestra API que permita peticiones desde cualquier origen.
# Esto es seguro para nuestro entorno de desarrollo local.
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], # Permitir todos los métodos (GET, POST, etc.)
    allow_headers=["*"], # Permitir todas las cabeceras
)
# ============================================

# --- Dependencia ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# (El resto del archivo sigue exactamente igual...)
# --- Endpoints para Usuarios ---
@app.post("/users/", response_model=schemas.User)
def create_new_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)

@app.get("/users/", response_model=List[schemas.User])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = crud.get_users(db, skip=skip, limit=limit)
    return users

# --- ¡NUEVO ENDPOINT! ---
@app.get("/documents/", response_model=List[schemas.Document])
def read_documents(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retorna una lista de todos los documentos.
    """
    documents = crud.get_documents(db, skip=skip, limit=limit)
    return documents

# --- Endpoints para Documentos ---
@app.post("/users/{user_id}/documents/", response_model=schemas.Document)
def upload_document_for_user(user_id: uuid.UUID, file: UploadFile = File(...), db: Session = Depends(get_db)):
    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    document_id = uuid.uuid4()
    storage_path = f"originals/{document_id}/{file.filename}"

    s3_client.s3.upload_fileobj(file.file, s3_client.BUCKET_NAME, storage_path)

    return crud.create_document_for_user(
        db=db, user_id=user_id, filename=file.filename, storage_path=storage_path, document_id=document_id
    )

@app.post("/documents/{document_id}/sign")
def sign_existing_document(document_id: uuid.UUID, db: Session = Depends(get_db)):
    doc = crud.get_document(db, document_id=document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status != "PENDING_SIGNATURE":
        raise HTTPException(status_code=400, detail=f"Document is already in status {doc.status}")

    try:
        file_obj = s3_client.s3.get_object(Bucket=s3_client.BUCKET_NAME, Key=doc.storage_path_original)
        file_content = file_obj["Body"].read()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not download file from S3: {e}")

    sha256_hash = hashlib.sha256(file_content).digest()

    try:
        signature = crypto_client.sign_hash(sha256_hash)
    except Exception as e:
        print(f"ERROR signing with HSM: {e}")
        raise HTTPException(status_code=500, detail="HSM signing operation failed")

    crud.create_signature_for_document(db, document_id=document_id, signature_bytes=signature)
    crud.update_document_status(db, document_id=document_id, status="SIGNED")

    return {"status": "ok", "message": f"Document {document_id} signed successfully."}

# --- Endpoint de Bienvenida ---
@app.get("/")
def read_root():
    return {"status": "ok", "message": "¡Bienvenido al Servicio de Firma Digital!"}
import uuid
import datetime
# ¡NUEVA IMPORTACIÓN! Importamos 'Optional' para compatibilidad con Python 3.9
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

class UserBase(BaseModel):
    email: EmailStr
    # CAMBIO: Reemplazamos 'str | None' por 'Optional[str]'
    name: Optional[str] = None

class UserCreate(UserBase):
    pass

class User(UserBase):
    id: uuid.UUID
    created_at: datetime.datetime
    model_config = ConfigDict(from_attributes=True)

# --- Schemas para Documentos ---

class DocumentBase(BaseModel):
    original_filename: str

class Document(DocumentBase):
    id: uuid.UUID
    user_id: uuid.UUID
    status: str
    created_at: datetime.datetime
    storage_path_original: str
    
    model_config = ConfigDict(from_attributes=True)
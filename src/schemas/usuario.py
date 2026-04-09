from pydantic import BaseModel, EmailStr
from typing import Optional

# Modelo para crear un nuevo usuario
class CrearUsuarioRequest(BaseModel):
    email: EmailStr
    password: str
    nombre: str
    telefono: str
    rol: str  # mesero, cajero, administrador
    sede_id: Optional[int]
    security_question: str
    security_answer: str

# Modelo para la respuesta al crear o actualizar un usuario
class UsuarioResponse(BaseModel):
    id: int
    email: str
    rol: str
    sede_id: Optional[int]
    activo: bool
    class Config:
        from_attributes = True

# Modelo para actualizar un usuario existente
class ActualizarUsuarioRequest(BaseModel):
    email: Optional[EmailStr] = None
    nombre: Optional[str] = None
    telefono: Optional[str] = None
    sede_id: Optional[int] = None
    security_question: Optional[str] = None
    security_answer: Optional[str] = None
    password: Optional[str] = None
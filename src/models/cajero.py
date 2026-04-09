from sqlalchemy import Column, Integer, String, ForeignKey
from src.database import Base

class Cajero(Base):
    __tablename__ = "cajeros"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    telefono = Column(String(20))
    sede_id = Column(Integer, ForeignKey("sedes.id"), nullable=False)
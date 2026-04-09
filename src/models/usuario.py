from sqlalchemy import Column, Integer, String, Boolean, Text
from src.database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    rol = Column(String(50), nullable=False)
    sede_id = Column(Integer, nullable=True)
    activo = Column(Boolean, default=True)
    security_question = Column(String(255), nullable=False)
    security_answer_hash = Column(Text, nullable=False)
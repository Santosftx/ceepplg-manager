from sqlalchemy import Column, Integer, String
from app.database.connection import Base


class Perfil(Base):
    __tablename__ = "perfis"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(30), nullable=False) 
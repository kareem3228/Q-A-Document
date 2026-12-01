from database import Base
from sqlalchemy import Column,Integer,String,ForeignKey,Text
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from sqlalchemy import UniqueConstraint
class Chunks(Base):
    __tablename__="chunks"
    id=Column(Integer,primary_key=True)
    file_name=Column(String,nullable=False)
    chunk_index=Column(Integer,nullable=False)
    text=Column(Text,nullable=False)
    embedding=Column(Vector(384),nullable=False)
    __table_args__=(UniqueConstraint("file_name","chunk_index"),)
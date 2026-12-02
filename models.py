from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    instock = Column(Boolean, nullable=False)
    description = Column(String, nullable=True)

class User (Base):
    __tablename__ = "users"

    id = Column(Integer,primary_key=True,index=True)
    name = Column(String,nullable=False)
    email = Column (String,unique=True,nullable=False)
    password_hash = Column(String, nullable=True)
    role = Column(String, default="user", nullable=False)
    
    posts = relationship("Post",back_populates= "owner")
    
class Post (Base):
    __tablename__ = "posts"

    id = Column (Integer,primary_key=True,index=True)
    title = Column (String,nullable=False)
    content = Column (String,nullable=False)

    user_id = Column (Integer,ForeignKey("users.id"),nullable = False,index = True)
    owner = relationship ("User",back_populates="posts")
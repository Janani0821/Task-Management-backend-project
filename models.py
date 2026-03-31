from sqlalchemy import Boolean,Column,Integer,ForeignKey,String,DateTime,func
from database import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__="user"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    email = Column(String)
    password = Column(String)
    task = relationship("Task", back_populates="user")

class Task(Base):
    __tablename__="task"
    task_id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)    
    status = Column(String)
    created_at = Column(DateTime, server_default=func.current_date())
    updated_at = Column(DateTime, server_default=func.current_date())
    owner_id = Column(Integer, ForeignKey("user.id")) 
    user = relationship("User", back_populates="task")
    
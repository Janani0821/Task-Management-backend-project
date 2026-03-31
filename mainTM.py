from fastapi import FastAPI, Depends, HTTPException
from typing import List,Annotated, Optional
from sqlalchemy.orm import Session
from pydantic import BaseModel
from passlib.hash import pbkdf2_sha256
import models
from database import engine,SessionLocal
from passlib.context import CryptContext



pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


app = FastAPI()


models.Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
dbdependency = Annotated[Session,Depends(get_db)]         

class RegisterUser(BaseModel):
    username: str
    email: str
    password: str
    
class LoginUser(BaseModel):
    email: str
    password: str    
    
class AddTask(BaseModel):
    user_name: str
    title: str
    description: str
    status: str
    
class UpdateTask(BaseModel):
    title: str | None = None
    description: str | None = None
    status: str | None = None
    
    

    
    
@app.post("/register")
def register_user(user:RegisterUser, db:dbdependency):
    
    hashed_pw = pwd_context.hash(user.password)
    
    db_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_pw
        )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/login")
def user_login(data: LoginUser,db:dbdependency):
    email_verify = db.query(models.User).filter(models.User.email == data.email).first()
    #return {"email": data.email}
    
    if email_verify:
        if pwd_context.verify(data.password, email_verify.password):    
            return "Success"
        else:
            return "Invalid Credentials"
    else:
        return "Failed"
    
    
    
@app.post("/add_task")
def add_task(data: AddTask,db:dbdependency):
    db_user = db.query(models.User).filter(models.User.username == data.user_name).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_task = models.Task(
        user=db_user,
        title=data.title,
        description=data.description,
        status=data.status,
        )
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task
    
    
@app.get("/{user_name}/tasks")
def get_tasks(user_name: str, db: dbdependency):
    user = db.query(models.User).filter(models.User.username == user_name).first()
    #select * from user where user_name.id == owner_id
    tasks = db.query(models.Task).filter(models.Task.owner_id == user.id).all()
    return tasks


@app.get("/tasks/{id}")
def get_task(id: int, db:dbdependency):
    task = db.query(models.Task).filter(models.Task.owner_id == id).first()
    return task



@app.put("/tasks/{id}")
def update_task(id: int,data:UpdateTask, db:dbdependency):
    
    task = db.query(models.Task).filter(models.Task.owner_id == id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = data.dict(exclude_unset=True)
    
    for key, value in update_data.items():
        setattr(task, key, value)
        
    db.commit()
    db.refresh(task)
    db.close()

    return task    



@app.delete("/tasks/{id}")
def delete_task(id: int, db: dbdependency):
    task = db.query(models.Task).filter(models.Task.owner_id == id).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(task)
    db.commit()
    return "Task deleted successfully!"


@app.get("/tasks")
def get_details_filtering(db: dbdependency, status: Optional[str] = None):
    
    query = db.query(models.Task).filter(models.Task.status == status)
    
    return query.all()
    
    
@app.get("/task/limit/pagination")
def get_details_pagination(db: dbdependency,limit: int=1, skip: int=0):
    print("hi")
    query = db.query(models.Task).all()
    print(query)

    query = db.query(models.Task).offset(skip).limit(limit).all()
    return query

    
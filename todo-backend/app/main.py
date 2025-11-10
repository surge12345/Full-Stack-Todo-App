"""
Main FastAPI application module.
Defines API endpoints and application configuration.
"""

import logging
from fastapi import FastAPI, Depends, HTTPException, status, Request, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import Base, get_db, engine
from models import User, Todo
from schemas import UserCreate, UserResponse, Token, TodoCreate, TodoResponse, TodoUpdate
from auth import create_access_token, verify_token, get_password_hash, verify_password
from user_service import UserService
from typing import Optional

# Configuring logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Creates and drops database tables

Base.metadata.create_all(bind=engine)
logger.info("Database tables created successfully.")

# Initialization of FastAPI application

app = FastAPI(
    title="Todo Backend API",
    description="A secure To-Do application backend with user authentication",
    version="1.0.0"
)

# Configuration of CORS

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security scheme for Bearer token

security = HTTPBearer()

# Dependency to get current user from token

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials
    username = verify_token(token)
    user = UserService.get_user_by_username(db, username)
    return user

# Middleware for request logging

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url}")
    try:
        response = await call_next(request)
        logger.info(f"Request completed: {request.method} {request.url} - Status: {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Request failed: {request.method} {request.url} - Error: {str(e)}")
        raise e

# Health check endpoint

@app.get("/")
async def root():
    return {
        "message": "Todo Backend API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }

# User registration endpoint

@app.post("/register")
async def register(
    request: Request,
    username: Optional[str] = Form(None),
    email: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    if not all([username, email, password]):
        try:
            body = await request.json()
            username = body.get('username') or username
            email = body.get('email') or email
            password = body.get('password') or password
        except Exception as e:
            logger.error(f"Error parsing JSON body: {str(e)}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid input format")
    
    if not all([username, email, password]):
        logger.warning("Missing required fields for registration.")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Missing required fields.")

    logger.info(f"Registration attempt for: {username}, {email}")
    
    try:
        existing_user_by_username = db.query(User).filter(User.username == username).first()
        existing_user_by_email = db.query(User).filter(User.email == email).first()
        
        if existing_user_by_username:
            logger.warning(f"Username already registered: {username}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already registered")
            
        if existing_user_by_email:
            logger.warning(f"Email already registered: {email}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")
        
        hashed_password = get_password_hash(password)
        new_user = User(username=username, email=email, hashed_password=hashed_password)
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        logger.info(f"User registered successfully: {username}")
        
        return {"message": "User registered successfully"}
        
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Registration Failed")

# User login endpoint

@app.post("/login")
async def login(
    request: Request,
    username: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    if not all([username, password]):
        try:
            body = await request.json()
            username = body.get('username') or username
            password = body.get('password') or password
        except Exception as e:
            logger.error(f"Error parsing JSON body: {str(e)}")
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid input format")
    
    if not all([username, password]):
        logger.warning("Missing required fields for login.")
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Missing required fields.")

    logger.info(f"Login attempt for user: {username}")
    
    try:
        user = db.query(User).filter(User.username == username).first()
        
        # Checks if the user exists
        if not user:
            logger.warning(f"Login failed - user not found: {username}")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
        
        # Verification of password
        if not verify_password(password, user.hashed_password):
            logger.warning(f"Login failed - invalid password for user: {username}")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")
        
        access_token = create_access_token(data={"sub": user.username})
        logger.info(f"Login successful for user: {username}")
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email
            }
        }
        
    except Exception as e:
        logger.error(f"Unexpected error during login for user {username}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Log in Failed")

# Protected endpoint

@app.get("/protected")
async def protected_route(current_user: UserResponse = Depends(get_current_user)):
    logger.info(f"Access to protected route by user: {current_user.username}")
    return {
        "message": "This is a protected route",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email
        },
        "access_granted": True
    }

# Additional todo endpoints
@app.post("/todos", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo: TodoCreate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"Creating todo for user: {current_user.username}")
    
    try:
        db_todo = Todo(
            title=todo.title,
            description=todo.description,
            user_id=current_user.id
        )
        db.add(db_todo)
        db.commit()
        db.refresh(db_todo)

        logger.info(f"Todo created successfully for user: {current_user.username}")
        return db_todo
    
    except Exception as e:
        logger.error(f"Error creating todo: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create todo")

@app.get("/todos", response_model=list[TodoResponse])
async def get_todos(
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"Fetching todos for user: {current_user.username}")
    
    try:
        todos = db.query(Todo).filter(Todo.user_id == current_user.id).order_by(Todo.created_at.desc()).all()
        logger.info(f"Found {len(todos)} todos for user: {current_user.username}")
        return todos
        
    except Exception as e:
        logger.error(f"Error fetching todos: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch todos")

@app.get("/todos/{todo_id}", response_model=TodoResponse)
async def get_todo(
    todo_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):  
    logger.info(f"Fetching todo {todo_id} for user: {current_user.username}")
    
    try:
        todo = db.query(Todo).filter(Todo.id == todo_id, Todo.user_id == current_user.id).first()
        
        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        return todo 
    
    except Exception as e:
        logger.error(f"Error fetching todo {todo_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to fetch todo")  
    
@app.put("/todos/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"Updating todo {todo_id} for user: {current_user.username}")

    try:
        todo = db.query(Todo).filter(Todo.id == todo_id, Todo.user_id == current_user.id).first()
        
        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        
        update_data = todo_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(todo, field, value)
        
        db.commit()
        db.refresh(todo)
        
        logger.info(f"Todo {todo_id} updated successfully")
        return todo
        
    except Exception as e:
        logger.error(f"Error updating todo {todo_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update todo")
    
@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"Deleting todo {todo_id} for user: {current_user.username}")    

    try:
        todo = db.query(Todo).filter(Todo.id == todo_id, Todo.user_id == current_user.id).first()
        
        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        
        db.delete(todo)
        db.commit()
        
        logger.info(f"Todo {todo_id} deleted successfully")

    except Exception as e:
        logger.error(f"Error deleting todo {todo_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete todo")

@app.patch("/todos/{todo_id}/toggle", response_model=TodoResponse)
async def toggle_todo_complete(
    todo_id: int,
    current_user: UserResponse = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logger.info(f"Toggling completion for todo {todo_id} for user: {current_user.username}")
    
    try:
        todo = db.query(Todo).filter(Todo.id == todo_id, Todo.user_id == current_user.id).first()

        if not todo:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Todo not found")
        
        todo.completed = not todo.completed
        db.commit()
        db.refresh(todo)
        
        logger.info(f"Todo {todo_id} completion toggled to: {todo.completed}")
        return todo
    
    except Exception as e:
        logger.error(f"Error toggling todo {todo_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to toggle todo completion")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
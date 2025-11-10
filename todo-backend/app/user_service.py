"""
User service layer for business logic.
Separates data access from API endpoints.
"""

from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from models import User
from schemas import UserCreate
from auth import get_password_hash, verify_password

class UserService:
    """
    Service class for user-related operations.
    """
    
    #Creating a new user in the database

    @staticmethod
    def create_user(db: Session, user: UserCreate) -> User:
        
        # Checking if user with email already exists
        db_user_by_email = db.query(User).filter(User.email == user.email).first()
        if db_user_by_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Checking if user with username already exists
        db_user_by_username = db.query(User).filter(User.username == user.username).first()
        if db_user_by_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )
        
        # Creating new user
        hashed_password = get_password_hash(user.password)
        db_user = User(
            email=user.email,
            username=user.username,
            hashed_password=hashed_password
        )
        
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        return db_user
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> User:
        
        #Authenticating a user with username and password.
        
        # Finding user by username
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )
        
        # Verification of password
        if not verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )
        
        return user
    
    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User:
        """
        Getting user by username.
        
        Args:
            db (Session): Database session
            username (str): The username to search for
            
        Returns:
            User: The user object
            
        Raises:
            HTTPException: If user not found
        """
        user = db.query(User).filter(User.username == username).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return user
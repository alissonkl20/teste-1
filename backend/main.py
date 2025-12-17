from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
import sqlite3
import re

# Secret key and algorithm for JWT
SECRET_KEY = "your_secret_key"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    password = password[:72]
    return pwd_context.hash(password)

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

# User model
class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class UserInDB(User):
    hashed_password: str

# In-memory user database
fake_users_db = {
    "testuser": {
        "username": "testuser",
        "full_name": "Test User",
        "email": "testuser@example.com",
        "hashed_password": get_password_hash("password"),
        "disabled": False,
    }
}

def get_user(db, username: str):
    if username in db:
        user_dict = db[username]
        return UserInDB(**user_dict)

def authenticate_user(fake_db, username: str, password: str):
    user = get_user(fake_db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Welcome to the FastAPI project!"}

@app.post("/token")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(fake_users_db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
async def read_users_me(current_user: User = Depends(oauth2_scheme)):
    return current_user

# Task model
class Task(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    status: str
    created_at: datetime
    due_date: Optional[datetime] = None

# Initialize SQLite database
DATABASE_URL = "tasks.db"

def init_db():
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    # Create tasks table if it doesn't exist
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            due_date TEXT
        )
        """
    )
    conn.commit()
    conn.close()

# Call init_db to ensure the database is initialized
init_db()

# Create a task
@app.post("/tasks/", response_model=Task)
def create_task(task: Task):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tasks (id, title, description, status, created_at, due_date) VALUES (?, ?, ?, ?, ?, ?)",
        (task.id, task.title, task.description, task.status, task.created_at.isoformat(), task.due_date.isoformat() if task.due_date else None)
    )
    conn.commit()
    conn.close()
    return task

# Read all tasks
@app.get("/tasks/", response_model=List[Task])
def read_tasks():
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, status, created_at, due_date FROM tasks")
    rows = cursor.fetchall()
    conn.close()
    return [
        Task(
            id=row[0],
            title=row[1],
            description=row[2],
            status=row[3],
            created_at=datetime.fromisoformat(row[4]),
            due_date=datetime.fromisoformat(row[5]) if row[5] else None
        )
        for row in rows
    ]

# Read a single task by ID
@app.get("/tasks/{task_id}", response_model=Task)
def read_task(task_id: int):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, status, created_at, due_date FROM tasks WHERE id = ?", (task_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return Task(
            id=row[0],
            title=row[1],
            description=row[2],
            status=row[3],
            created_at=datetime.fromisoformat(row[4]),
            due_date=datetime.fromisoformat(row[5]) if row[5] else None
        )
    raise HTTPException(status_code=404, detail="Task not found")

# Update a task
@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, updated_task: Task):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE tasks
        SET title = ?, description = ?, status = ?, created_at = ?, due_date = ?
        WHERE id = ?
        """,
        (
            updated_task.title,
            updated_task.description,
            updated_task.status,
            updated_task.created_at.isoformat(),
            updated_task.due_date.isoformat() if updated_task.due_date else None,
            task_id
        )
    )
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return updated_task

# Delete a task
@app.delete("/tasks/{task_id}", response_model=dict)
def delete_task(task_id: int):
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"message": "Task deleted successfully"}

# Create users table in SQLite
def init_users_table():
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()

# Initialize users table
init_users_table()

# Validate strong password
def is_strong_password(password: str) -> bool:
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True

# Create a user
@app.post("/users/", response_model=dict)
def create_user(username: str, password: str):
    if not is_strong_password(password):
        raise HTTPException(
            status_code=400, detail="Password must be at least 8 characters long, include uppercase, lowercase, numbers, and special characters."
        )
    hashed_password = get_password_hash(password)
    conn = sqlite3.connect(DATABASE_URL)
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, hashed_password) VALUES (?, ?)",
            (username, hashed_password)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Username already exists.")
    finally:
        conn.close()
    return {"message": "User created successfully."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3004)
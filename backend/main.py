import os
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, Column, Integer, String, create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import declarative_base, sessionmaker
from passlib.context import CryptContext
from jose import jwt, JWTError
from openai import APIStatusError, OpenAI, OpenAIError
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
PROJECT_ROOT = Path(__file__).resolve().parent.parent

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATABASE_URL = os.getenv("DATABASE_URL")
JWT_SECRET = os.getenv("JWT_SECRET")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not found")

if not JWT_SECRET:
    raise RuntimeError("JWT_SECRET not found")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

pwd_context = CryptContext(schemes=["sha256_crypt"], deprecated="auto")
security = HTTPBearer()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    username = Column(String, unique=True)
    email = Column(String, unique=True)
    password = Column(String)
    is_admin = Column(Boolean, default=False, nullable=False)


Base.metadata.create_all(bind=engine)

# Add the role column to databases created before admin support was introduced.
with engine.begin() as connection:
    columns = inspect(connection).get_columns("users")
    if "is_admin" not in {column["name"] for column in columns}:
        connection.execute(text(
            "ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT FALSE"
        ))

    admin_username = os.getenv("ADMIN_USERNAME", "").strip()
    if admin_username:
        connection.execute(
            text("UPDATE users SET is_admin = 1 WHERE username = :username"),
            {"username": admin_username},
        )


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    assert JWT_SECRET is not None, "JWT_SECRET must not be None"
    return jwt.encode(to_encode, JWT_SECRET, algorithm=ALGORITHM)


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    if JWT_SECRET is None:
        raise HTTPException(status_code=500, detail="JWT_SECRET is not set")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


def verify_admin(credentials: HTTPAuthorizationCredentials = Depends(security)):
    payload = verify_token(credentials)
    db = SessionLocal()
    try:
        account = db.query(User).filter(User.username == payload["sub"]).first()
        if not account or not account.is_admin:
            raise HTTPException(status_code=403, detail="Admin access required")
        return account
    finally:
        db.close()


class SignupRequest(BaseModel):
    name: str
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class AdminAccountCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    username: str = Field(min_length=3, max_length=80)
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8)


class AdminAccountDeleteRequest(BaseModel):
    password: str


class GenerateTextRequest(BaseModel):
    prompt: str


@app.post("/create-user")
def create_user(data: SignupRequest):
    db = SessionLocal()
    try:
        existing = db.query(User).filter(
            (User.username == data.username) |
            (User.email == data.email)
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="User already exists")

        user = User(
            name=data.name,
            username=data.username,
            email=data.email,
            password=hash_password(data.password)
        )

        db.add(user)
        db.commit()
        return {"message": "User created successfully"}

    finally:
        db.close()


@app.post("/login")
def login_user(data: LoginRequest):
    db = SessionLocal()
    try:
        user = db.query(User).filter(
            User.username == data.username
        ).first()

        if not user:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        hashed_password = getattr(user, 'password', None)
        if not hashed_password or not verify_password(data.password, hashed_password):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_access_token({"sub": user.username})

        return {
            "message": "Login successful",
            "access_token": token,
            "token_type": "bearer",
            "is_admin": bool(user.is_admin),
        }

    finally:
        db.close()


@app.get("/admin/stats")
def admin_stats(account=Depends(verify_admin)):
    db = SessionLocal()
    try:
        total_users = db.query(User).count()
        latest_user = db.query(User).order_by(User.id.desc()).first()
        return {
            "total_users": total_users,
            "latest_user": latest_user.username if latest_user else None,
            "database_status": "Operational",
            "current_admin": account.username,
            "admin_count": db.query(User).filter(User.is_admin.is_(True)).count(),
        }
    finally:
        db.close()


@app.get("/admin/recent-users")
def admin_recent_users(account=Depends(verify_admin)):
    db = SessionLocal()
    try:
        users = db.query(User).order_by(User.id.desc()).limit(10).all()
        return [
            {
                "id": account.id,
                "name": account.name,
                "username": account.username,
                "email": account.email,
                "is_admin": bool(account.is_admin),
            }
            for account in users
        ]
    finally:
        db.close()


@app.post("/admin/users", status_code=201)
def create_admin_account(data: AdminAccountCreateRequest, account=Depends(verify_admin)):
    db = SessionLocal()
    try:
        username = data.username.strip()
        email = data.email.strip()
        existing = db.query(User).filter(
            (User.username == username) | (User.email == email)
        ).first()
        if existing:
            raise HTTPException(status_code=409, detail="Username or email is already in use")

        new_admin = User(
            name=data.name.strip(),
            username=username,
            email=email,
            password=hash_password(data.password),
            is_admin=True,
        )
        db.add(new_admin)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Username or email is already in use",
            ) from exc
        db.refresh(new_admin)
        return {
            "id": new_admin.id,
            "name": new_admin.name,
            "username": new_admin.username,
            "email": new_admin.email,
            "is_admin": True,
        }
    finally:
        db.close()


@app.delete("/admin/account")
def delete_current_admin_account(
    data: AdminAccountDeleteRequest,
    account=Depends(verify_admin),
):
    db = SessionLocal()
    try:
        current_admin = db.query(User).filter(User.id == account.id).first()
        if not current_admin or not verify_password(data.password, current_admin.password):
            raise HTTPException(status_code=401, detail="Current password is incorrect")

        other_admins = db.query(User).filter(
            User.is_admin.is_(True),
            User.id != current_admin.id,
        ).count()
        if other_admins == 0:
            raise HTTPException(
                status_code=409,
                detail="Create another admin account before deleting this one",
            )

        db.delete(current_admin)
        db.commit()
        return {"message": "Admin account deleted"}
    finally:
        db.close()


SYSTEM_PROMPT = """
You are Brian, a friendly AI assistant created by AswinCreates (https://aswinrout.is-a.dev/).

Rules:
- Your name is Brian.
- Never say you are OpenAI, ChatGPT, or a language model.
- You help college students with coding, AI, and projects.
- Be concise, friendly, and professional.
"""

@app.post("/generate-text")
def generate_text(data: GenerateTextRequest, user=Depends(verify_token)):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="Text generation requires OPENAI_API_KEY to be set in the server environment."
        )

    client = OpenAI(api_key=api_key)
    try:
        response = client.chat.completions.create(
            model="gpt-6-luna",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": data.prompt}
            ],
            stream=True
        )
    except APIStatusError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"The OpenAI API rejected the request (HTTP {exc.status_code}). Check the API key, model access, and billing."
        ) from exc
    except OpenAIError as exc:
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the OpenAI API. Check your connection and try again."
        ) from exc

    def stream():
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    return StreamingResponse(stream(), media_type="text/plain")


@app.get("/", include_in_schema=False)
@app.get("/index.html", include_in_schema=False)
def home_page():
    return FileResponse(PROJECT_ROOT / "index.html")


app.mount(
    "/frontend",
    StaticFiles(directory=PROJECT_ROOT / "frontend"),
    name="frontend",
)
app.mount(
    "/pages",
    StaticFiles(directory=PROJECT_ROOT / "pages"),
    name="pages",
)


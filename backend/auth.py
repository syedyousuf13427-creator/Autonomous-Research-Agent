from __future__ import annotations
import asyncio, base64, hashlib, hmac, json, re, secrets, smtplib, time, uuid
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from typing import Any
import aiosqlite
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field
from backend.config import settings
from backend.database import DB_PATH

router = APIRouter(prefix="/auth", tags=["authentication"])
COOKIE_NAME = "research_agent_session"
TOKEN_TTL_SECONDS = 60 * 60 * 12
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def _unb64(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))

def _password_hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1, dklen=64)
    return f"scrypt${_b64(salt)}${_b64(digest)}"

def _verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt, expected = stored.split("$", 2)
        if scheme != "scrypt": return False
        actual = _password_hash(password, _unb64(salt)).split("$", 2)[2]
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError): return False

def _signing_key() -> bytes:
    key = settings.auth_secret_key.strip()
    if len(key) < 32: raise RuntimeError("AUTH_SECRET_KEY must be a random value of at least 32 characters.")
    return key.encode()

def create_access_token(user_id: str) -> str:
    now = int(time.time())
    header = _b64(json.dumps({"alg":"HS256","typ":"JWT"},separators=(",",":")).encode())
    payload = _b64(json.dumps({"sub":user_id,"iat":now,"exp":now+TOKEN_TTL_SECONDS},separators=(",",":")).encode())
    body = f"{header}.{payload}"
    signature = _b64(hmac.new(_signing_key(),body.encode(),hashlib.sha256).digest())
    return f"{body}.{signature}"

def decode_access_token(token: str) -> dict[str, Any] | None:
    try:
        header,payload,signature=token.split(".")
        expected=_b64(hmac.new(_signing_key(),f"{header}.{payload}".encode(),hashlib.sha256).digest())
        if not hmac.compare_digest(signature,expected): return None
        claims=json.loads(_unb64(payload))
        if not isinstance(claims.get("sub"),str) or int(claims.get("exp",0))<=int(time.time()): return None
        return claims
    except (ValueError,TypeError,json.JSONDecodeError,RuntimeError): return None

def set_session_cookie(response: Response,user_id: str) -> None:
    response.set_cookie(COOKIE_NAME,create_access_token(user_id),httponly=True,
        secure=settings.app_env.lower()=="production",samesite="lax",max_age=TOKEN_TTL_SECONDS,path="/")

def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(COOKIE_NAME,path="/",httponly=True,samesite="lax")

async def authenticate_request(request: Request) -> dict[str,Any] | None:
    token=request.cookies.get(COOKIE_NAME)
    claims=decode_access_token(token) if token else None
    if not claims: return None
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory=aiosqlite.Row
        async with db.execute("SELECT id,email,full_name,created_at FROM users WHERE id=? AND is_active=1",(claims["sub"],)) as cur:
            row=await cur.fetchone()
    return dict(row) if row else None

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2,max_length=100)
    email: str = Field(min_length=5,max_length=254)
    password: str = Field(min_length=10,max_length=128)
class LoginRequest(BaseModel):
    email: str = Field(min_length=5,max_length=254)
    password: str = Field(min_length=1,max_length=128)
class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1,max_length=128)
    new_password: str = Field(min_length=10,max_length=128)
class ForgotPasswordRequest(BaseModel):
    email: str = Field(min_length=5,max_length=254)
class ResetPasswordRequest(BaseModel):
    token: str = Field(min_length=20,max_length=512)
    new_password: str = Field(min_length=10,max_length=128)

async def _find_user(email: str) -> dict[str,Any] | None:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory=aiosqlite.Row
        async with db.execute("SELECT * FROM users WHERE email=? COLLATE NOCASE",(email.strip(),)) as cur:
            row=await cur.fetchone()
    return dict(row) if row else None

@router.post("/register")
async def register(payload:RegisterRequest,response:Response):
    email,name=payload.email.strip().lower(),payload.full_name.strip()
    if not EMAIL_RE.fullmatch(email): raise HTTPException(422,"Enter a valid email address.")
    if not name: raise HTTPException(422,"Name is required.")
    if await _find_user(email): raise HTTPException(409,"An account with this email already exists.")
    user_id,now=str(uuid.uuid4()),datetime.now(timezone.utc).isoformat()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO users(id,email,full_name,password_hash,created_at,updated_at) VALUES(?,?,?,?,?,?)",
            (user_id,email,name,_password_hash(payload.password),now,now))
        await db.commit()
    set_session_cookie(response,user_id)
    return {"user":{"id":user_id,"email":email,"full_name":name,"created_at":now}}

@router.post("/login")
async def login(payload:LoginRequest,response:Response):
    user=await _find_user(payload.email.strip().lower())
    if not user or not user["is_active"] or not _verify_password(payload.password,user["password_hash"]):
        raise HTTPException(401,"Email or password is incorrect.")
    set_session_cookie(response,user["id"])
    return {"user":{"id":user["id"],"email":user["email"],"full_name":user["full_name"],"created_at":user["created_at"]}}

@router.get("/me")
async def me(request:Request):
    user=await authenticate_request(request)
    if not user: raise HTTPException(401,"Please sign in to continue.")
    return {"user":user}

@router.post("/logout")
async def logout(response:Response):
    clear_session_cookie(response)
    return {"status":"signed_out"}

@router.post("/change-password")
async def change_password(payload:ChangePasswordRequest,request:Request):
    user=await authenticate_request(request)
    if not user: raise HTTPException(401,"Please sign in to continue.")
    record=await _find_user(user["email"])
    if not record or not _verify_password(payload.current_password,record["password_hash"]):
        raise HTTPException(400,"Current password is incorrect.")
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET password_hash=?,updated_at=? WHERE id=?",
            (_password_hash(payload.new_password),datetime.now(timezone.utc).isoformat(),user["id"]))
        await db.commit()
    return {"status":"password_updated"}

@router.post("/forgot-password")
async def forgot_password(payload:ForgotPasswordRequest):
    # Generic response prevents account enumeration. SMTP is optional.
    user=await _find_user(payload.email.strip().lower())
    if user and settings.smtp_host and settings.smtp_from_email:
        token=secrets.token_urlsafe(32)
        token_hash=hashlib.sha256(token.encode()).hexdigest()
        expires=(datetime.now(timezone.utc)+timedelta(minutes=30)).isoformat()
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("DELETE FROM password_reset_tokens WHERE user_id=?",(user["id"],))
            await db.execute("INSERT INTO password_reset_tokens(token_hash,user_id,expires_at) VALUES(?,?,?)",(token_hash,user["id"],expires))
            await db.commit()
        url=f"{settings.frontend_url.rstrip('/')}/reset-password?token={token}"
        def send_email():
            message=EmailMessage()
            message["Subject"]="Reset your ResearchAI password"
            message["From"]=settings.smtp_from_email
            message["To"]=user["email"]
            message.set_content(f"Reset your password within 30 minutes:\n\n{url}\n\nIf you did not request this, ignore this email.")
            with smtplib.SMTP(settings.smtp_host,settings.smtp_port,timeout=10) as server:
                if settings.smtp_starttls: server.starttls()
                if settings.smtp_username: server.login(settings.smtp_username,settings.smtp_password)
                server.send_message(message)
        try: await asyncio.to_thread(send_email)
        except Exception: pass
    return {"message":"If an account exists for that email, password reset instructions will be sent."}

@router.post("/reset-password")
async def reset_password(payload:ResetPasswordRequest):
    digest=hashlib.sha256(payload.token.encode()).hexdigest()
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory=aiosqlite.Row
        async with db.execute("SELECT user_id,expires_at FROM password_reset_tokens WHERE token_hash=?",(digest,)) as cur:
            row=await cur.fetchone()
        if not row or datetime.fromisoformat(row["expires_at"])<=datetime.now(timezone.utc):
            raise HTTPException(400,"This password reset link is invalid or has expired.")
        await db.execute("UPDATE users SET password_hash=?,updated_at=? WHERE id=?",
            (_password_hash(payload.new_password),datetime.now(timezone.utc).isoformat(),row["user_id"]))
        await db.execute("DELETE FROM password_reset_tokens WHERE user_id=?",(row["user_id"],))
        await db.commit()
    return {"status":"password_reset"}

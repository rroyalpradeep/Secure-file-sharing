import os
import uuid
import aiofiles
from datetime import datetime, timedelta
from cryptography.fernet import Fernet
from itsdangerous import URLSafeTimedSerializer
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.database import File, DownloadToken
import secrets

# File configuration
UPLOAD_DIR = "uploads"
ALLOWED_EXTENSIONS = {".pptx", ".docx", ".xlsx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

# Create upload directory if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Encryption key for secure URLs (use environment variable in production)
ENCRYPTION_KEY = Fernet.generate_key()
cipher_suite = Fernet(ENCRYPTION_KEY)

# URL serializer for secure tokens
URL_SERIALIZER = URLSafeTimedSerializer("your-secret-key-for-urls")

def validate_file_type(filename: str) -> bool:
    """Validate if file type is allowed"""
    file_extension = os.path.splitext(filename)[1].lower()
    return file_extension in ALLOWED_EXTENSIONS

def generate_unique_filename(original_filename: str) -> str:
    """Generate unique filename to prevent conflicts"""
    file_extension = os.path.splitext(original_filename)[1]
    unique_id = str(uuid.uuid4())
    return f"{unique_id}{file_extension}"

async def save_file(file_content: bytes, filename: str) -> str:
    """Save file to disk and return file path"""
    file_path = os.path.join(UPLOAD_DIR, filename)
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(file_content)
    return file_path

def create_secure_download_token(file_id: int, user_id: int, db: Session) -> str:
    """Create secure download token for file"""
    # Generate unique token
    token = secrets.token_urlsafe(32)
    
    # Set expiration time (24 hours)
    expires_at = datetime.utcnow() + timedelta(hours=24)
    
    # Save token to database
    download_token = DownloadToken(
        token=token,
        file_id=file_id,
        user_id=user_id,
        expires_at=expires_at
    )
    db.add(download_token)
    db.commit()
    
    return token

def verify_download_token(token: str, user_id: int, db: Session) -> File:
    """Verify download token and return file if valid"""
    download_token = db.query(DownloadToken).filter(
        DownloadToken.token == token,
        DownloadToken.user_id == user_id,
        DownloadToken.is_used == False,
        DownloadToken.expires_at > datetime.utcnow()
    ).first()
    
    if not download_token:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or expired download token"
        )
    
    # Get file
    file = db.query(File).filter(File.id == download_token.file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Mark token as used
    download_token.is_used = True
    db.commit()
    
    return file

def get_file_size(file_path: str) -> int:
    """Get file size in bytes"""
    return os.path.getsize(file_path)

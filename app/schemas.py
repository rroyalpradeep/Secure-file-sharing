from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional

# Authentication schemas
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserSignup(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class UserResponse(BaseModel):
    id: int
    email: str
    user_type: str
    is_verified: bool
    created_at: datetime

# File schemas
class FileResponse(BaseModel):
    id: int
    original_filename: str
    file_size: int
    file_type: str
    uploaded_at: datetime
    uploader_email: str

class FileListResponse(BaseModel):
    files: List[FileResponse]
    total_count: int

class DownloadResponse(BaseModel):
    download_url: str
    expires_in_hours: int
    message: str

# General response schemas
class MessageResponse(BaseModel):
    message: str
    
class SignupResponse(BaseModel):
    message: str
    verification_url: str
    user_id: int

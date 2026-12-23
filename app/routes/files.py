from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File as FastAPIFile
from fastapi.responses import FileResponse as DownloadFileResponse
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db, User, File
from app.schemas import FileResponse, FileListResponse, DownloadResponse, MessageResponse
from app.auth import get_current_ops_user, get_current_client_user
from app.file_utils import (
    validate_file_type, generate_unique_filename, save_file, 
    create_secure_download_token, verify_download_token, get_file_size,
    MAX_FILE_SIZE
)
import os

router = APIRouter(prefix="/api/files", tags=["Files"])

@router.post("/upload", response_model=MessageResponse)
async def upload_file(
    file: UploadFile = FastAPIFile(...),
    current_user: User = Depends(get_current_ops_user),
    db: Session = Depends(get_db)
):
    """Upload file - Only for Ops Users"""
    
    # Validate file type
    if not validate_file_type(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only .pptx, .docx, and .xlsx files are allowed"
        )
    
    # Read file content
    file_content = await file.read()
    
    # Validate file size
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum limit of {MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    # Generate unique filename
    unique_filename = generate_unique_filename(file.filename)
    
    # Save file
    file_path = await save_file(file_content, unique_filename)
    
    # Save file info to database
    file_record = File(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(file_content),
        file_type=os.path.splitext(file.filename)[1].lower(),
        uploader_id=current_user.id
    )
    
    db.add(file_record)
    db.commit()
    
    return MessageResponse(message=f"File '{file.filename}' uploaded successfully")

@router.get("/list", response_model=FileListResponse)
async def list_files(
    current_user: User = Depends(get_current_client_user),
    db: Session = Depends(get_db)
):
    """List all uploaded files - Only for Client Users"""
    
    files = db.query(File).join(User).all()
    
    file_responses = []
    for file in files:
        file_responses.append(FileResponse(
            id=file.id,
            original_filename=file.original_filename,
            file_size=file.file_size,
            file_type=file.file_type,
            uploaded_at=file.uploaded_at,
            uploader_email=file.uploader.email
        ))
    
    return FileListResponse(
        files=file_responses,
        total_count=len(file_responses)
    )

@router.get("/download/{file_id}", response_model=DownloadResponse)
async def get_download_url(
    file_id: int,
    current_user: User = Depends(get_current_client_user),
    db: Session = Depends(get_db)
):
    """Get secure download URL for file - Only for Client Users"""
    
    # Check if file exists
    file = db.query(File).filter(File.id == file_id).first()
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Create secure download token
    token = create_secure_download_token(file_id, current_user.id, db)
    
    # Generate secure download URL
    download_url = f"http://localhost:8000/api/files/secure-download/{token}"
    
    return DownloadResponse(
        download_url=download_url,
        expires_in_hours=24,
        message="Use this secure URL to download the file. It expires in 24 hours and can only be used once."
    )

@router.get("/secure-download/{token}")
async def secure_download(
    token: str,
    current_user: User = Depends(get_current_client_user),
    db: Session = Depends(get_db)
):
    """Secure file download using token - Only for Client Users"""
    
    # Verify token and get file
    file = verify_download_token(token, current_user.id, db)
    
    # Check if file exists on disk
    if not os.path.exists(file.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found on server"
        )
    
    # Return file
    return DownloadFileResponse(
        path=file.file_path,
        filename=file.original_filename,
        media_type='application/octet-stream'
    )

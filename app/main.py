from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, files
from app.database import Base, engine

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Secure File Sharing System",
    description="A secure file sharing system with role-based access control",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(files.router)

@app.get("/")
async def root():
    return {
        "message": "Secure File Sharing System API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "ops_login": "POST /api/auth/ops/login",
            "client_signup": "POST /api/auth/client/signup",
            "client_login": "POST /api/auth/client/login",
            "verify_email": "GET /api/auth/verify-email",
            "upload_file": "POST /api/files/upload",
            "list_files": "GET /api/files/list",
            "get_download_url": "GET /api/files/download/{file_id}",
            "secure_download": "GET /api/files/secure-download/{token}"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

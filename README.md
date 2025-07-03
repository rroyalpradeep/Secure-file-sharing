# Secure File Sharing System

A secure file-sharing system built with FastAPI that supports two types of users with role-based access control.

## Features

### Ops User Capabilities
- Login with credentials
- Upload files (only .pptx, .docx, .xlsx formats)
- File type validation and size limits

### Client User Capabilities
- Sign up with email verification
- Email verification via secure token
- Login after email verification
- List all uploaded files
- Download files via secure encrypted URLs
- Time-limited download tokens (24 hours)

## Security Features

- JWT-based authentication
- Role-based access control
- Email verification for client users
- Secure file upload with type validation
- Encrypted download URLs with expiration
- One-time use download tokens
- File size limits (10MB max)

## Installation

1. Install dependencies:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

2. Create an ops user for testing:
\`\`\`bash
python scripts/create_ops_user.py
\`\`\`

3. Run the application:
\`\`\`bash
uvicorn app.main:main --reload
\`\`\`

The API will be available at `http://localhost:8000`

## API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /api/auth/ops/login` - Ops user login
- `POST /api/auth/client/signup` - Client user signup
- `GET /api/auth/verify-email` - Email verification
- `POST /api/auth/client/login` - Client user login

### File Operations
- `POST /api/files/upload` - Upload file (Ops only)
- `GET /api/files/list` - List all files (Client only)
- `GET /api/files/download/{file_id}` - Get secure download URL (Client only)
- `GET /api/files/secure-download/{token}` - Download file with token (Client only)

## Testing with Postman

1. Import the `postman_collection.json` file into Postman
2. The collection includes all API endpoints with proper authentication
3. Variables are automatically set for tokens after successful login

### Test Flow

1. **Login as Ops User**:
   - Email: `ops@example.com`
   - Password: `password123`

2. **Upload Files** (as Ops user):
   - Upload .pptx, .docx, or .xlsx files

3. **Sign up as Client User**:
   - Use any email and password
   - Check console for verification URL (in development mode)

4. **Verify Email**:
   - Use the verification token from signup response

5. **Login as Client User**:
   - Use the same credentials from signup

6. **List Files** (as Client user):
   - View all uploaded files

7. **Download Files** (as Client user):
   - Get secure download URL
   - Use the URL to download the file

## Security Considerations

- Change `SECRET_KEY` in production
- Use environment variables for sensitive data
- Configure proper CORS settings
- Use HTTPS in production
- Set up proper email service (currently using development mode)
- Implement rate limiting
- Add input validation and sanitization
- Use proper database in production (PostgreSQL recommended)

## File Storage

Files are stored in the `uploads/` directory with unique filenames to prevent conflicts.

## Database

Uses SQLite for development. For production, consider using PostgreSQL or MySQL.

## Email Service

Currently configured for development (prints verification links to console). 
For production, configure proper SMTP settings in `app/email_service.py`.

import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio

# Email configuration (use environment variables in production)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL_ADDRESS = "your-email@gmail.com"
EMAIL_PASSWORD = "your-app-password"

async def send_verification_email(to_email: str, verification_token: str):
    """Send verification email to user"""
    try:
        # Create message
        message = MIMEMultipart()
        message["From"] = EMAIL_ADDRESS
        message["To"] = to_email
        message["Subject"] = "Verify Your Email - File Sharing System"
        
        # Email body
        verification_url = f"http://localhost:8000/api/auth/verify-email?token={verification_token}"
        body = f"""
        <html>
        <body>
            <h2>Welcome to File Sharing System!</h2>
            <p>Please click the link below to verify your email address:</p>
            <a href="{verification_url}" style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px;">Verify Email</a>
            <p>Or copy and paste this URL in your browser:</p>
            <p>{verification_url}</p>
            <p>This link will expire in 24 hours.</p>
        </body>
        </html>
        """
        
        message.attach(MIMEText(body, "html"))
        
        # Send email
        await aiosmtplib.send(
            message,
            hostname=SMTP_SERVER,
            port=SMTP_PORT,
            start_tls=True,
            username=EMAIL_ADDRESS,
            password=EMAIL_PASSWORD,
        )
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

# For development/testing - print verification link instead of sending email
async def send_verification_email_dev(to_email: str, verification_token: str):
    """Development version - prints verification link instead of sending email"""
    verification_url = f"http://localhost:8000/api/auth/verify-email?token={verification_token}"
    print(f"\n=== EMAIL VERIFICATION ===")
    print(f"To: {to_email}")
    print(f"Verification URL: {verification_url}")
    print(f"========================\n")
    return True

from celery import Task
from celery_app import celery_app
import httpx
from core.config import settings
import logging

logger = logging.getLogger(__name__)

EMAILJS_API_URL = "https://api.emailjs.com/api/v1.0/email/send"

class EmailTask(Task):
    """Base task with retry logic"""
    autoretry_for = (Exception,)
    retry_kwargs = {"max_retries": 3}
    retry_backoff = True


@celery_app.task(base=EmailTask, name="tasks.send_otp_email")
def send_otp_email(email: str, name: str, otp: str):
    """Send OTP verification email via EmailJS"""
    if not all([settings.EMAILJS_SERVICE_ID, settings.EMAILJS_TEMPLATE_ID_OTP, settings.EMAILJS_PUBLIC_KEY]):
        raise ValueError("EmailJS configuration is incomplete")
    
    payload = {
        "service_id": settings.EMAILJS_SERVICE_ID,
        "template_id": settings.EMAILJS_TEMPLATE_ID_OTP,
        "user_id": settings.EMAILJS_PUBLIC_KEY,
        "accessToken": settings.EMAILJS_PRIVATE_KEY,
        "template_params": {
            "to_email": email.strip(),
            "to_name": name,
            "otp": otp,
            "project_name": settings.APP_NAME
        }
    }
    
    try:
        with httpx.Client() as client:
            response = client.post(EMAILJS_API_URL, json=payload)
            response.raise_for_status()
            
        logger.info(f"OTP email sent via EmailJS to {email}")
        return {"success": True}
    
    except Exception as e:
        logger.error(f"Failed to send OTP email to {email} via EmailJS: {str(e)}")
        raise


@celery_app.task(base=EmailTask, name="tasks.send_welcome_email")
def send_welcome_email(email: str, name: str):
    """Send welcome email after verification via EmailJS"""
    if not all([settings.EMAILJS_SERVICE_ID, settings.EMAILJS_TEMPLATE_ID_WELCOME, settings.EMAILJS_PUBLIC_KEY]):
        raise ValueError("EmailJS configuration is incomplete")
    
    payload = {
        "service_id": settings.EMAILJS_SERVICE_ID,
        "template_id": settings.EMAILJS_TEMPLATE_ID_WELCOME,
        "user_id": settings.EMAILJS_PUBLIC_KEY,
        "accessToken": settings.EMAILJS_PRIVATE_KEY,
        "template_params": {
            "to_email": email.strip(),
            "to_name": name,
            "project_name": settings.APP_NAME
        }
    }
    
    try:
        with httpx.Client() as client:
            response = client.post(EMAILJS_API_URL, json=payload)
            response.raise_for_status()
            
        logger.info(f"Welcome email sent via EmailJS to {email}")
        return {"success": True}
    except Exception as e:
        logger.error(f"Failed to send welcome email to {email} via EmailJS: {str(e)}")
        raise

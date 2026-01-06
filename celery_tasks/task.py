import asyncio

from pydantic import EmailStr

from config.celery import celery_app
from config.logger import logger
from services.email import send_user_verification_email
from services.ingest_file import process_and_store_document


@celery_app.task(name='celery_tasks.task.send_email')
def send_email(email: EmailStr, token: str):
    """
    Background task to send mail to user.

    Args:
        email (str): User email address.
        token (str): user email verification token

    Returns:
        boolean: Return true if mail sent else false.
    """
    logger.info(f"[CELERY] Sending email to {email}")
    is_mail_send = asyncio.run(send_user_verification_email(email, token))
    return is_mail_send


@celery_app.task(name='celery_tasks.task.ingest_document')
def ingest_document(file_path: str, file_name: str, user_id: str):
    """
    Background task to ingest the document into vector database.

    Args:
        file_path (str): Document file path.
        file_name (str): Document name.
        user_id (str): Authenticated User id.

        Returns:
            boolean: Return true if mail sent else false.
        """
    logger.info(f"[CELERY] Ingesting {file_name} document.")
    try:
        process_and_store_document(file_path, file_name,user_id)
    except Exception as e:
        logger.error(f"[CELERY] Failed while Ingesting {file_name} document.")
        raise
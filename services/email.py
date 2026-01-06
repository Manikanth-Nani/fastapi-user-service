from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from pydantic import EmailStr

from config.logger import logger
from config.settings import settings

# message configuration
conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD= settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS = True,
    MAIL_SSL_TLS=False,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)


async def send_user_verification_email(user_email: EmailStr, token):
    """
    This function will send verification mail to the user.

    Args:
        user_email (str): User email address.
        token(str): verification token

    Returns:
        boolean: Return true if mail sent else false.
    """
    message = MessageSchema(
        subject=settings.EMAIL_SUBJECT,
        recipients=[user_email],
        body=settings.EMAIL_BODY.format(localhost=settings.LOCALHOST_URL, token=token),
        subtype=settings.EMAIL_SUBTYPE
    )

    try:
        fast_mail = FastMail(conf)
        await fast_mail.send_message(message)
        logger.info(f"Mail sent to {user_email}")
        return True
    except Exception as e:
        logger.error(f"Unable to send email to {user_email}: {e}")
        return False

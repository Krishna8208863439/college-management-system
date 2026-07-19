"""Email notification service."""
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def send_password_reset_email(email: str, user_id: str) -> None:
    """Send password reset link via email."""
    reset_link = f"http://localhost:5173/reset-password?token={user_id}"
    body = f"""
    Hello,

    You requested a password reset for your AI Smart College account.
    Click the link below to reset your password (valid for 1 hour):

    {reset_link}

    If you did not request this, please ignore this email.

    Best regards,
    AI Smart College Team
    """
    await _send_email(
        to=email,
        subject="Password Reset Request — AI Smart College",
        body=body,
    )


async def send_attendance_alert(
    guardian_email: str,
    student_name: str,
    subject_name: str,
    attendance_pct: float,
) -> None:
    """Alert parent when student attendance drops below 75%."""
    body = f"""
    Dear Parent/Guardian,

    This is an automated attendance alert for {student_name}.

    Subject: {subject_name}
    Current Attendance: {attendance_pct:.1f}%
    Required Attendance: 75%

    Please encourage your ward to attend classes regularly.
    Students with attendance below 75% may be barred from examinations.

    Log in to the Parent Portal for detailed attendance information.

    Best regards,
    AI Smart College — Academic Office
    """
    await _send_email(
        to=guardian_email,
        subject=f"⚠️ Attendance Alert — {student_name}",
        body=body,
    )


async def send_fee_reminder(
    email: str,
    student_name: str,
    amount_due: float,
    due_date: str,
) -> None:
    """Send fee payment reminder."""
    body = f"""
    Dear {student_name},

    This is a reminder that your fee payment is due.

    Amount Due: ₹{amount_due:,.2f}
    Due Date: {due_date}

    Please log in to the Student Portal to complete your payment online.
    Late payments may attract a penalty of ₹100/day.

    Best regards,
    AI Smart College — Accounts Office
    """
    await _send_email(
        to=email,
        subject="Fee Payment Reminder — AI Smart College",
        body=body,
    )


async def send_result_notification(
    email: str,
    student_name: str,
    exam_name: str,
    grade: str,
) -> None:
    """Notify student when exam results are published."""
    body = f"""
    Dear {student_name},

    Your results for {exam_name} have been published.

    Grade: {grade}

    Log in to the Student Portal to view your detailed marksheet.

    Best regards,
    AI Smart College — Examination Cell
    """
    await _send_email(
        to=email,
        subject=f"Results Published: {exam_name}",
        body=body,
    )


async def _send_email(to: str, subject: str, body: str) -> None:
    """
    Core email sender — uses FastAPI-Mail / SMTP.
    Falls back to logging in development mode.
    """
    from app.core.config import settings

    if not settings.MAIL_USERNAME:
        # Development mode: log instead of sending
        logger.info(
            f"[EMAIL LOG] To: {to}\nSubject: {subject}\n"
            f"Body (first 100 chars): {body[:100]}..."
        )
        return

    try:
        import smtplib
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = settings.MAIL_FROM
        msg["To"] = to
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(settings.MAIL_SERVER, settings.MAIL_PORT) as server:
            if settings.MAIL_TLS:
                server.starttls()
            server.login(settings.MAIL_USERNAME, settings.MAIL_PASSWORD)
            server.sendmail(settings.MAIL_FROM, to, msg.as_string())

        logger.info(f"Email sent to {to}: {subject}")
    except Exception as e:
        logger.error(f"Failed to send email to {to}: {e}")

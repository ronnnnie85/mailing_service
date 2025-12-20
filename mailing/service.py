from smtplib import SMTPException


from django.core.mail import send_mail
from django.utils import timezone

from config import settings
from mailing.models import MailingAttempt


def send_single_email(mailing, recipient):
    try:
        send_mail(
            subject=mailing.message.subject,
            message=mailing.message.body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[recipient.email],
            fail_silently=False,
        )

        return {"status": "success", "response": "Сообщение успешно доставлено"}

    except SMTPException as e:
        error_msg = str(e)
        return {"status": "failed", "response": error_msg}


def send_message(mailing):
    if mailing.status == "completed":
        MailingAttempt.objects.create(
            mailing=mailing,
            status="failed",
            server_response="Рассылка уже завершена",
        )
        return {"success": 0, "total": 0, "errors": ["Рассылка уже завершена"]}

    if mailing.status != "started":
        mailing.status = "started"
        mailing.save()

    success_count = 0
    errors = []
    recipients = mailing.recipients.all()
    total = recipients.count()

    for recipient in recipients:
        result = send_single_email(mailing, recipient)

        if result["status"] == "success":
            success_count += 1
        else:
            errors.append(f"{recipient.email}: {result['response']}")

    mailing_attempt = MailingAttempt.objects.create(
        mailing=mailing,
        status="success" if success_count > 0 else "failed",
        server_response=f"Завершено: {success_count}/{total} успешно",
    )

    mailing_attempt.save()

    if mailing.end_datetime and mailing.end_datetime <= timezone.now():
        mailing.status = "completed"
    elif success_count > 0:
        mailing.status = "started"
    else:
        mailing.status = "created"
    mailing.save()

    return {"success": success_count, "total": total, "errors": errors}

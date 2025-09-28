from smtplib import SMTPException

from django.core.mail import send_mail

from mailing.models import MailingAttempt


def send_message(mailings):
    for mailing in mailings:
        try:
            send_mail(mailing)
            MailingAttempt.objects.create(status='success', server_response='Доставлено', mailing=mailing.pk)
        except SMTPException as e:
            MailingAttempt.objects.create(status='failed', server_response=e, mailing=mailing.pk)




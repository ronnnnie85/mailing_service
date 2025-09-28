from datetime import datetime

from django.core.validators import EmailValidator, MinValueValidator
from django.db import models

class Recipient(models.Model):
    name = models.CharField(max_length=100, verbose_name="Ф. И. О.")
    email = models.EmailField(max_length=255, unique=True, validators=[EmailValidator()], verbose_name="Email адрес")
    comment = models.TextField(verbose_name="Комментарий", blank=True, null=True)


class Message(models.Model):
    body = models.TextField(verbose_name="Тело письма")
    subject = models.CharField(max_length=255, verbose_name="Тема письма", blank=True, null=True)


class MailingMessage(models.Model):
    STATUS_CHOICES = [
        ('completed', 'Завершена'),
        ('created', 'Создана'),
        ('started', 'Запущена'),
    ]

    start_datetime = models.DateTimeField(verbose_name="Дата и время первой отправки")
    end_datetime = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    status = models.CharField(verbose_name="Статус", max_length=20, choices=STATUS_CHOICES, default='created')
    message = models.ForeignKey(Message, on_delete=models.CASCADE, verbose_name="Сообщение")
    recipients = models.ManyToManyField(Recipient, verbose_name="Получатели")


class MailingAttempt(models.Model):
    STATUS_CHOICES = [
        ('success', 'Успешно'),
        ('failed', 'Не успешно'),
    ]

    attempt_datetime = models.DateTimeField(verbose_name="Дата и время попытки", auto_now_add=True)
    status = models.CharField(verbose_name="Статус", max_length=20, choices=STATUS_CHOICES)
    server_response = models.TextField(verbose_name="Ответ почтового сервера", blank=True, null=True)
    mailing = models.ForeignKey(MailingMessage, on_delete=models.CASCADE, verbose_name="Рассылка")
    recipient = models.ForeignKey(Recipient, on_delete=models.CASCADE, verbose_name="Получатель", blank=True, null=True)
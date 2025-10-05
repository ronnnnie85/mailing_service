from time import timezone

from django.core.validators import EmailValidator, MinValueValidator
from django.db import models

from config import settings


class Recipient(models.Model):
    name = models.CharField(max_length=100, verbose_name="Ф. И. О.")
    email = models.EmailField(
        max_length=255,
        unique=True,
        validators=[EmailValidator()],
        verbose_name="Email адрес",
    )
    comment = models.TextField(verbose_name="Комментарий", blank=True, null=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Владелец",
    )

    def __str__(self):
        return f"{self.name} ({self.email})"

    class Meta:
        verbose_name = "получатель"
        verbose_name_plural = "получатели"
        permissions = [
            ("view_all_recipients", "Can view all recipients"),
        ]


class Message(models.Model):
    body = models.TextField(verbose_name="Тело письма")
    subject = models.CharField(
        max_length=255, verbose_name="Тема письма", blank=True, null=True
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Владелец",
    )

    def __str__(self):
        return self.subject

    class Meta:
        verbose_name = "сообщение"
        verbose_name_plural = "сообщения"


class MailingMessage(models.Model):
    STATUS_CHOICES = [
        ("completed", "Завершена"),
        ("created", "Создана"),
        ("started", "Запущена"),
    ]

    start_datetime = models.DateTimeField(verbose_name="Дата и время первой отправки")
    end_datetime = models.DateTimeField(verbose_name="Дата и время окончания отправки")
    status = models.CharField(
        verbose_name="Статус", max_length=20, choices=STATUS_CHOICES, default="created"
    )
    message = models.ForeignKey(
        Message, on_delete=models.CASCADE, verbose_name="Сообщение"
    )
    recipients = models.ManyToManyField(Recipient, verbose_name="Получатели")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name="Владелец",
    )

    def __str__(self):
        return f"Рассылка {self.id} - {self.get_status_display()}"

    def is_active(self):
        now = timezone.now()
        return self.status == "started" and self.start_time <= now <= self.end_time

    class Meta:
        verbose_name = "рассылка"
        verbose_name_plural = "рассылки"
        permissions = [
            ("view_all_mailings", "Can view all mailings"),
            ("disable_mailing", "Can disable mailing"),
        ]


class MailingAttempt(models.Model):
    STATUS_CHOICES = [
        ("success", "Успешно"),
        ("failed", "Не успешно"),
    ]

    attempt_datetime = models.DateTimeField(
        verbose_name="Дата и время попытки", auto_now_add=True
    )
    status = models.CharField(
        verbose_name="Статус", max_length=20, choices=STATUS_CHOICES
    )
    server_response = models.TextField(
        verbose_name="Ответ почтового сервера", blank=True, null=True
    )
    mailing = models.ForeignKey(
        MailingMessage, on_delete=models.CASCADE, verbose_name="Рассылка"
    )

    def __str__(self):
        return f"Попытка {self.id} - {self.get_status_display()}"

    class Meta:
        verbose_name = "попытка рассылки"
        verbose_name_plural = "попытки рассылок"

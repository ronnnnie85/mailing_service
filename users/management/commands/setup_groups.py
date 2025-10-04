from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from mailing.models import Recipient, MailingMessage
from users.models import CustomUser


class Command(BaseCommand):
    help = "Setup user groups and permissions for admin panel"

    def handle(self, *args, **options):

        manager_group, created = Group.objects.get_or_create(name="Managers")

        content_type_recipient = ContentType.objects.get_for_model(Recipient)
        content_type_mailing = ContentType.objects.get_for_model(MailingMessage)
        content_type_user = ContentType.objects.get_for_model(CustomUser)

        manager_permissions = []

        try:
            manager_permissions.append(
                Permission.objects.get(
                    codename="view_all_recipients", content_type=content_type_recipient
                )
            )
        except Permission.DoesNotExist:
            pass

        try:
            manager_permissions.append(
                Permission.objects.get(
                    codename="view_all_mailings", content_type=content_type_mailing
                )
            )
        except Permission.DoesNotExist:
            pass

        try:
            manager_permissions.append(
                Permission.objects.get(
                    codename="view_user", content_type=content_type_user
                )
            )
            manager_permissions.append(
                Permission.objects.get(
                    codename="change_user", content_type=content_type_user
                )
            )
        except Permission.DoesNotExist:
            pass

        if manager_permissions:
            manager_group.permissions.set(manager_permissions)

        self.stdout.write(self.style.SUCCESS("Группы и права настроены успешно"))

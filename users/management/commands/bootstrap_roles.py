# users/management/commands/bootstrap_roles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType

from App.models import RareCar, UploadedFile  # подставь нужные модели

class Command(BaseCommand):
    help = "Создаёт группы и назначает базовые права"

    def handle(self, *args, **options):
        app_label = "App".lower()  # app_label обычно нижний регистр имени приложения: "app"

        ct_car = ContentType.objects.get_for_model(RareCar)
        ct_up  = ContentType.objects.get_for_model(UploadedFile)

        # Получаем нужные разрешения
        perms = {
            # RareCar стандартные
            "add_car": Permission.objects.get(codename="add_rarecar", content_type=ct_car),
            "change_car": Permission.objects.get(codename="change_rarecar", content_type=ct_car),
            "delete_car": Permission.objects.get(codename="delete_rarecar", content_type=ct_car),
            "view_car": Permission.objects.get(codename="view_rarecar", content_type=ct_car),

            # UploadedFile (если нужно разрешать загрузку)
            "add_upload": Permission.objects.get(codename="add_uploadedfile", content_type=ct_up),
            "view_upload": Permission.objects.get(codename="view_uploadedfile", content_type=ct_up),
        }

        # Кастомное право (если добавлял в Meta)
        try:
            perms["publish_car"] = Permission.objects.get(codename="can_publish_car", content_type=ct_car)
        except Permission.DoesNotExist:
            perms["publish_car"] = None

        # Группы
        editors, _ = Group.objects.get_or_create(name="Редакторы")
        moderators, _ = Group.objects.get_or_create(name="Модераторы")
        viewers, _ = Group.objects.get_or_create(name="Зрители")
        #uploaders, _ = Group.objects.get_or_create(name="Загрузчики")

        # Наполняем группы правами
        editors_perms = [perms["add_car"], perms["change_car"], perms["view_car"]]
        if perms.get("publish_car"): editors_perms.append(perms["publish_car"])
        editors.permissions.set([p for p in editors_perms if p])

        moderators_perms = [perms["delete_car"], perms["view_car"]]
        moderators.permissions.set([p for p in moderators_perms if p])

        viewers.permissions.set([perms["view_car"]])

        

        self.stdout.write(self.style.SUCCESS("Группы и права настроены."))
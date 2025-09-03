# App/management/commands/fill_carprofiles.py
from django.core.management.base import BaseCommand
from django.db import transaction
from App.models import RareCar, CarProfile

DATA = {
    # slug: {engine, power_hp, top_speed_kmh, produced_units}
    "alfa-romeo-8c-2900b": {
        "engine": "2.9 л R8 DOHC, двойной нагнетатель Roots",
        "power_hp": 180,
        "top_speed_kmh": 185,   # ≈115 mph
        "produced_units": 32,
    },
    "aston-martin-db5": {
        "engine": "4.0 л R6 DOHC",
        "power_hp": 282,
        "top_speed_kmh": 233,   # 145 mph
        "produced_units": 1059,
    },
    "bmw-507": {
        "engine": "3.2 л V8 OHV (алюминиевый блок)",
        "power_hp": 150,
        "top_speed_kmh": 196,   # 122 mph
        "produced_units": 252,
    },
    "bugatti-type-57sc-atlantic": {
        "engine": "3.3 л R8 DOHC, компрессор (SC)",
        "power_hp": 200,
        "top_speed_kmh": 217,   # 135 mph
        "produced_units": 4,
    },
    "citroen-ds19": {
        "engine": "1.9 л R4, OHV",
        "power_hp": 75,
        "top_speed_kmh": 140,   # типичное значение для DS 19
        "produced_units": 1455746,  # вся линейка DS
    },
    "ferrari-250-gto": {
        "engine": "3.0 л V12 Colombo",
        "power_hp": 296,        # ~300 PS
        "top_speed_kmh": 280,
        "produced_units": 36,
    },
    "ferrari-288-gto": {
        "engine": "2.9 л V8 twin-turbo",
        "power_hp": 400,        # номинально 400 PS
        "top_speed_kmh": 304,
        "produced_units": 272,
    },
    "ford-gt40": {
        "engine": "4.7–7.0 л V8 (Mk I–II), дорожн. Mk III 4.7 л",
        "power_hp": 306,        # Mk III
        "top_speed_kmh": 274,   # для Mk III
        "produced_units": 105,  # всего всех версий
    },
    "jaguar-e-type-38": {
        "engine": "3.8 л R6 XK DOHC (тройные SU)",
        "power_hp": 265,
        "top_speed_kmh": 229,   # замеры для 3.8
        "produced_units": None, # можно уточнить по серии/кузову
    },
    "lamborghini-miura-p400": {
        "engine": "3.9 л V12 (транспак)",
        "power_hp": 350,
        "top_speed_kmh": 260,
        "produced_units": 275,  # P400
    },
    "lancia-stratos-hf": {
        "engine": "2.4 л V6 Dino (Stradale)",
        "power_hp": 190,
        "top_speed_kmh": 232,
        "produced_units": 492,
    },
    "maserati-a6g-54": {
        "engine": "2.0 л R6 DOHC (тройные Weber)",
        "power_hp": 150,
        "top_speed_kmh": 200,
        "produced_units": 60,
    },
    "mclaren-f1": {
        "engine": "6.1 л BMW S70/2 V12",
        "power_hp": 618,
        "top_speed_kmh": 386,   # 386.4 км/ч рекорд XP5
        "produced_units": 106,
    },
    "mercedes-300sl-gullwing": {
        "engine": "3.0 л R6, механический впрыск",
        "power_hp": 215,
        "top_speed_kmh": 260,   # до ~263 км/ч на шоссе
        "produced_units": 1400, # купе W198 I
    },
    "porsche-356-speedster": {
        "engine": "1.6 л оппозитный B4, OHV",
        "power_hp": 75,         # 1600 Super как ориентир
        "top_speed_kmh": 160,
        "produced_units": 4144, # всего Speedster
    },
    "porsche-959": {
        "engine": "2.85 л оппозитный B6 twin-turbo",
        "power_hp": 444,        # 450 PS
        "top_speed_kmh": 317,
        "produced_units": 292,  # серийные 1987–88
    },
    "shelby-cobra-427": {
        "engine": "7.0 л Ford FE 427 V8",
        "power_hp": 425,
        "top_speed_kmh": 264,   # 164 mph (427)
        "produced_units": 260,  # ориентир по 427 (вкл. S/C)
    },
    "toyota-2000gt": {
        "engine": "2.0 л I6 DOHC (3M)",
        "power_hp": 148,        # 150 PS
        "top_speed_kmh": 217,   # 135 mph
        "produced_units": 351,
    },
}

class Command(BaseCommand):
    help = "Создать/обновить CarProfile для всех машин по slug из словаря DATA"

    def handle(self, *args, **kwargs):
        created, updated, skipped = 0, 0, 0
        with transaction.atomic():
            for slug, payload in DATA.items():
                try:
                    car = RareCar.objects.get(slug=slug)
                except RareCar.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f"Пропущено: нет RareCar со slug='{slug}'"))
                    skipped += 1
                    continue

                profile, is_created = CarProfile.objects.get_or_create(car=car)
                for field, value in payload.items():
                    setattr(profile, field, value)
                profile.save()
                if is_created:
                    created += 1
                    self.stdout.write(self.style.SUCCESS(f"Создан профиль для: {car.name}"))
                else:
                    updated += 1
                    self.stdout.write(self.style.NOTICE(f"Обновлён профиль для: {car.name}"))

        self.stdout.write(self.style.SUCCESS(
            f"Готово! Создано: {created}, обновлено: {updated}, пропущено: {skipped}"
        ))

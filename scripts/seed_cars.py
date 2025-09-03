from django.db import transaction
from App.models import RareCar, Brand, Tag

# --- ТЕГИ (создаются только новые, существующие не трогаем) ---
tags_data = [
    ("iconic", "Икона"),
    ("racing", "Гоночный"),
    ("homologation", "Гомологация"),
    ("limited", "Лимитированная серия"),
    ("supercar", "Суперкар"),
    ("prewar", "Довоенный"),
    ("design", "Дизайн"),
    ("innovation", "Инновации"),
    ("v12", "V12"),
]

# --- 15 машин (ФОТО оставляем пустыми; свои 3 модели мы тут намеренно НЕ дублируем) ---
cars = [
    {
        "slug": "aston-martin-db5",
        "name": "Aston Martin DB5",
        "year": 1963, "origin": "Великобритания",
        "brand": ("Aston Martin", "UK", "aston-martin"),
        "short": (
            "Классический гран-туризмо с алюминиевой надстройкой Superleggera и британским шармом. "
            "DB5 стал культурным символом благодаря фильмам о Бонде, но ценится и за механику: "
            "качественная сборка, богатая отделка и надежность сделали его эталоном 60-х."
        ),
        "tags": ["iconic", "design", "limited"],
    },
    {
        "slug": "jaguar-e-type-38",
        "name": "Jaguar E-Type Series 1 3.8",
        "year": 1961, "origin": "Великобритания",
        "brand": ("Jaguar", "UK", "jaguar"),
        "short": (
            "Его называли «самой красивой машиной». Длинный капот, идеальные пропорции и технический прогресс: "
            "дисковые тормоза по кругу, независимая задняя подвеска, живой 3.8 R6 — для начала 60-х это прорыв."
        ),
        "tags": ["iconic", "design"],
    },
    {
        "slug": "porsche-356-speedster",
        "name": "Porsche 356 Speedster",
        "year": 1954, "origin": "Германия",
        "brand": ("Porsche", "Germany", "porsche"),
        "short": (
            "Минималистичный спидстер с низким стеклом и легким кузовом. "
            "Отточенная «воздушная» техника и небольшая масса дарили отклик и контроль, "
            "сделав 356 Speedster культовым «водительским» Porsche."
        ),
        "tags": ["iconic", "racing", "limited"],
    },
    {
        "slug": "lamborghini-miura-p400",
        "name": "Lamborghini Miura P400",
        "year": 1966, "origin": "Италия",
        "brand": ("Lamborghini", "Italy", "lamborghini"),
        "short": (
            "Авто, переопределившее понятие «суперкар»: центральный V12, поперечная компоновка, "
            "фантастический дизайн Бертони. Miura совместила театральность внешности с реальной скоростью."
        ),
        "tags": ["supercar", "v12", "iconic"],
    },
    {
        "slug": "alfa-romeo-8c-2900b",
        "name": "Alfa Romeo 8C 2900B",
        "year": 1938, "origin": "Италия",
        "brand": ("Alfa Romeo", "Italy", "alfa-romeo"),
        "short": (
            "Один из самых быстрых и дорогих довоенных гран-туризмо: компрессорный R8, кузова от лучших ателье, "
            "редчайший выпуск. Для коллекционеров — «святой Грааль»."
        ),
        "tags": ["prewar", "design", "limited"],
    },
    {
        "slug": "bugatti-type-57sc-atlantic",
        "name": "Bugatti Type 57SC Atlantic",
        "year": 1936, "origin": "Франция",
        "brand": ("Bugatti", "France", "bugatti"),
        "short": (
            "Один из самых редких и дорогих автомобилей в истории. Клёпаная «хребтовая» линия, "
            "низкий силуэт и компрессорная мощь — вершина довоенной инженерии и дизайна."
        ),
        "tags": ["prewar", "design", "limited"],
    },
    {
        "slug": "shelby-cobra-427",
        "name": "Shelby Cobra 427",
        "year": 1965, "origin": "США",
        "brand": ("Shelby", "USA", "shelby"),
        "short": (
            "Рецепт Шелби: легкое британское шасси AC + могучий американский V8. "
            "Версия 427 с «биг-блоком» превратила родстер в почти гоночный снаряд для дорог общего пользования."
        ),
        "tags": ["racing", "iconic", "limited"],
    },
    {
        "slug": "bmw-507",
        "name": "BMW 507",
        "year": 1956, "origin": "Германия",
        "brand": ("BMW", "Germany", "bmw"),
        "short": (
            "Ручная сборка, алюминиевый кузов и элегантный дизайн подарили 507 статус иконы. "
            "Из-за высокой цены выпуск был крошечным, поэтому сегодня это редчайшая жемчужина аукционов."
        ),
        "tags": ["design", "limited", "iconic"],
    },
    {
        "slug": "toyota-2000gt",
        "name": "Toyota 2000GT",
        "year": 1967, "origin": "Япония",
        "brand": ("Toyota", "Japan", "toyota"),
        "short": (
            "Первый японский суперкар и витрина инженерных амбиций: дисковые тормоза, независимая подвеска, "
            "стройная рядная «шестёрка». Помог сформировать имидж Японии как силы в мире спорткаров."
        ),
        "tags": ["iconic", "design", "limited"],
    },
    {
        "slug": "maserati-a6g-54",
        "name": "Maserati A6G/54",
        "year": 1954, "origin": "Италия",
        "brand": ("Maserati", "Italy", "maserati"),
        "short": (
            "Редкая серия с кузовами от Frua, Allemano и Zagato. "
            "Аристократичный гран-туризмо с легким спортивным характером и богатой родословной Maserati."
        ),
        "tags": ["design", "limited"],
    },
    {
        "slug": "lancia-stratos-hf",
        "name": "Lancia Stratos HF",
        "year": 1973, "origin": "Италия",
        "brand": ("Lancia", "Italy", "lancia"),
        "short": (
            "Гомологационный монстр для ралли: центральный V6 Ferrari, ультракороткая база и клиновидный кузов. "
            "Три титула WRC подряд сделали Stratos легендой автоспорта."
        ),
        "tags": ["homologation", "racing", "iconic"],
    },
    {
        "slug": "citroen-ds19",
        "name": "Citroën DS 19",
        "year": 1955, "origin": "Франция",
        "brand": ("Citroën", "France", "citroen"),
        "short": (
            "Революция в массе: гидропневматическая подвеска, дисковые тормоза, аэродинамика. "
            "Эталон комфорта и прогресса, оказавший огромное влияние на индустрию."
        ),
        "tags": ["innovation", "design", "iconic"],
    },
    {
        "slug": "ferrari-288-gto",
        "name": "Ferrari 288 GTO",
        "year": 1984, "origin": "Италия",
        "brand": ("Ferrari", "Italy", "ferrari"),
        "short": (
            "Дорожная «ГТО» с битурбо V8 создавалась ради гомологации под отмененную группу B. "
            "Углепластик, низкая масса и бешеная тяга — предвестник эпохи гипербыстрых ограниченных Ferrari."
        ),
        "tags": ["supercar", "limited", "racing"],
    },
    {
        "slug": "porsche-959",
        "name": "Porsche 959",
        "year": 1986, "origin": "Германия",
        "brand": ("Porsche", "Germany", "porsche"),
        "short": (
            "Технологическая витрина Porsche: продвинутый полный привод, битурбо «оппозит», композиты, активная аэродинамика. "
            "Задал стандарт суперкаров конца 80-х."
        ),
        "tags": ["innovation", "supercar", "limited"],
    },
    {
        "slug": "mclaren-f1",
        "name": "McLaren F1",
        "year": 1992, "origin": "Великобритания",
        "brand": ("McLaren", "UK", "mclaren"),
        "short": (
            "Икона инженерного перфекционизма: центральное водительское место, атмосферный V12 BMW, "
            "титан и углепластик в конструкции. Долгие годы оставался рекордсменом среди атмосферных дорожных авто."
        ),
        "tags": ["supercar", "limited", "innovation", "v12"],
    },
]

@transaction.atomic
def seed_cars():
    # 1) теги
    tags_by_slug = {}
    for slug, name in tags_data:
        t, _ = Tag.objects.get_or_create(slug=slug, defaults={"name": name})
        tags_by_slug[slug] = t

    created, updated = 0, 0

    # 2) машины
    for c in cars:
        b_name, b_country, b_slug = c["brand"]
        brand, _ = Brand.objects.get_or_create(
            slug=b_slug,
            defaults={"name": b_name, "country": b_country},
        )

        defaults = {
            "name": c["name"],
            "year": c["year"],
            "origin": c["origin"],
            "short": c["short"],
            "brand": brand,
        }

        obj, is_created = RareCar.objects.get_or_create(
            slug=c["slug"],
            defaults=defaults,
        )

        # оставим картинки пустыми — ты добавишь позже
        if not obj.image1: obj.image1 = ""
        if not obj.image2: obj.image2 = ""
        if not obj.image3: obj.image3 = ""
        obj.save()

        # теги: ПОЛНОСТЬЮ задаём набор для этой машины
        obj.tags.set([tags_by_slug[s] for s in c["tags"] if s in tags_by_slug])

        if is_created:
            created += 1
            print(" + Создано:", obj.name)
        else:
            # мягко обновим основные поля, если запись уже была
            for k, v in defaults.items():
                setattr(obj, k, v)
            obj.save(update_fields=list(defaults.keys()) + ["image1", "image2", "image3"])
            updated += 1
            print(" ~ Обновлено:", obj.name)

    print("\nГотово. Добавлено:", created, "— Обновлено:", updated, "— Всего RareCar:", RareCar.objects.count())

seed_cars()

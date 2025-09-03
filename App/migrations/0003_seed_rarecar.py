from django.db import migrations

def seed_cars(apps, schema_editor):
    RareCar = apps.get_model('App', 'RareCar')
    data = [
        dict(slug='ferrari-250-gto', name='Ferrari 250 GTO', year=1962, origin='Италия', short='Легендарный гоночный автомобиль Ferrari, выпущенный ограниченной серией — икона коллекционного мира.',
             image1='cars/ferrari-250-gto/ferrari-250-gto-1.jpg', image2='cars/ferrari-250-gto/ferrari-250-gto-2.jpg', image3='cars/ferrari-250-gto/ferrari-250-gto-3.jpg'),
        dict(slug='mercedes-300sl-gullwing', name='Mercedes-Benz 300 SL Gullwing', year=1954, origin='Германия', short='Знаменитый «крыло чайки» с дверями вверх — один из самых узнаваемых спорткаров XX века.',
             image1='cars/mercedes-300sl-gullwing/mercedes-300sl-1.jpg', image2='cars/mercedes-300sl-gullwing/mercedes-300sl-2.jpg', image3='cars/mercedes-300sl-gullwing/mercedes-300sl-3.jpg'),
        dict(slug='ford-gt40', name='Ford GT40', year=1964, origin='США', short='Легенда Ле-Мана, четырежды побеждавшая в 24 часа Ле-Мана в конце 1960-х.',
             image1='cars/ford-gt40/ford-gt40-1.jpg', image2='cars/ford-gt40/ford-gt40-2.jpg', image3='cars/ford-gt40/ford-gt40-3.jpg'),
    ]
    for item in data:
        RareCar.objects.get_or_create(slug=item['slug'], defaults=item)

def unseed_cars(apps, schema_editor):
    RareCar = apps.get_model('App', 'RareCar')
    RareCar.objects.filter(slug__in=['ferrari-250-gto','mercedes-300sl-gullwing','ford-gt40']).delete()

class Migration(migrations.Migration):
    dependencies = [
        ('App', '0002_rarecar'),
    ]

    operations = [
        migrations.RunPython(seed_cars, reverse_code=unseed_cars),
    ] 
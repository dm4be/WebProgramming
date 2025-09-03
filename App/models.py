from django.db import models
from django.urls import reverse
from enum import Enum
from .utils import upload_to_random
from django.templatetags.static import static
from django.conf import settings

class UploadedFile(models.Model):
    original_name = models.CharField("Исходное имя", max_length=255)
    file = models.FileField("Файл", upload_to=upload_to_random)
    created_at = models.DateTimeField("Загружен", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Загруженный файл"
        verbose_name_plural = "Загруженные файлы"

    def __str__(self):
        return self.original_name

class Like(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    car  = models.ForeignKey("App.RareCar", on_delete=models.CASCADE, related_name="likes_qs")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "car"], name="uniq_like_user_car")
        ]

    def __str__(self):
        return f"{self.user} → {self.car}"
# --- Минимальный пользовательский менеджер ---
class RareCarManager(models.Manager):
    def by_slug(self, slug):
        return self.get(slug=slug)

# --- Базовые модели из проекта ---
class Celebrity(models.Model):
    name = models.CharField(max_length=100)
    profession = models.CharField(max_length=100)
    image = models.ImageField(upload_to='celebrities/')
    description = models.TextField()
    def __str__(self):
        return self.name

class Quote(models.Model):
    celebrity = models.ForeignKey(Celebrity, on_delete=models.CASCADE, related_name='quotes')
    text = models.TextField()
    action = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.IntegerField(default=0)
    def __str__(self):
        return f"{self.celebrity.name}: {self.text[:50]}..."

class Category(models.Model):
    name = models.CharField(max_length=50)
    description = models.TextField()
    quotes = models.ManyToManyField('Quote', related_name='categories')  # ← строковая ссылка
    def __str__(self):
        return self.name

# --- Перечисление (если нужно) ---
class Origin(Enum):
    GERMANY = "Германия"
    ITALY = "Италия"
    FRANCE = "Франция"
    USA = "США"

# --- Справочники для связей с RareCar ---
class Brand(models.Model):  # FK target
    name = models.CharField(max_length=80, unique=True)
    country = models.CharField(max_length=80, blank=True)
    slug = models.SlugField(max_length=100, unique=True)
    class Meta:
        verbose_name = "Бренд"
        verbose_name_plural = "Бренды"
    def __str__(self):
        return self.name

class Tag(models.Model):  # M2M target
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=70, unique=True)
    class Meta:
        verbose_name = "Тег"
        verbose_name_plural = "Теги"
    def __str__(self):
        return self.name
        
    def get_absolute_url(self):
        return reverse("cars_by_tag", kwargs={"tag_slug": self.slug})

# --- Основная модель ---
class RareCar(models.Model):
    slug = models.SlugField(max_length=64, unique=True, verbose_name="Слаг")
    name = models.CharField(max_length=120, verbose_name="Название")
    year = models.PositiveIntegerField(verbose_name="Год выпуска")
    origin = models.CharField(max_length=80, verbose_name="Страна происхождения")
    short = models.TextField(verbose_name="Краткое описание")
    image1 = models.CharField(max_length=255, blank=True, verbose_name="Изображение 1")
    image2 = models.CharField(max_length=255, blank=True, verbose_name="Изображение 2")
    image3 = models.CharField(max_length=255, blank=True, verbose_name="Изображение 3")
    is_featured = models.BooleanField("На витрине", default=False)  # НОВОЕ

    likes = models.PositiveIntegerField(default=0, verbose_name="Лайки")

    photo = models.ImageField(
        upload_to=upload_to_random,  # даёт датированные UUID-имена
        null=True, blank=True,
        verbose_name="Фото"
    )
    # связи
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name="cars",
        verbose_name="Бренд"
    )
    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="cars",
        verbose_name="Теги"
    )

    objects = RareCarManager()  # ← теперь менеджер объявлен выше

    class Meta:
        verbose_name = 'Раритетный автомобиль'
        verbose_name_plural = 'Раритетные автомобили'
        permissions = [
            ("can_feature_car", "Может выводить авто на витрину"),  # НОВОЕ
        ]

    def __str__(self):
        return f"{self.name} ({self.year})"
    
    def _smart_url(self, p: str | None):
        if not p:
            return None
        p = p.strip()
        # Абсолютные и /media/... используем как есть
        if p.startswith("http://") or p.startswith("https://") or p.startswith("/"):
            return p
        # Наши загруженные через форму файлы мы кладём как 'uploads/...'
        if p.startswith("uploads/"):
            return settings.MEDIA_URL.rstrip("/") + "/" + p
        # Иначе считаем это путём в STATIC
        return static(p)

    @property
    def image1_url(self):
        return self._smart_url(self.image1)

    @property
    def image2_url(self):
        return self._smart_url(self.image2)

    @property
    def image3_url(self):
        return self._smart_url(self.image3)
    

    @property
    def image_urls(self):
        urls = []
        if self.photo:
            urls.append(self.photo.url)  # MEDIA
        for u in (self.image1_url, self.image2_url, self.image3_url):
            if u:
                urls.append(u)
        return urls

class CarProfile(models.Model):  # One-to-one
    car = models.OneToOneField(
        RareCar,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    engine = models.CharField(max_length=80, blank=True)
    power_hp = models.PositiveIntegerField(null=True, blank=True)
    top_speed_kmh = models.PositiveIntegerField(null=True, blank=True)
    produced_units = models.PositiveIntegerField(null=True, blank=True)
    class Meta:
        verbose_name = "Профиль авто"
        verbose_name_plural = "Профили авто"
    def __str__(self):
        return f"Профиль: {self.car.name}"

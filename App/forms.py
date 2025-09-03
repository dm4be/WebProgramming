# App/forms.py (фрагмент с корректной табуляцией)
import os
import uuid
from django import forms
from django.utils import timezone
from django.core.files.storage import default_storage
from django.core.validators import (
    MinLengthValidator, MaxLengthValidator, MinValueValidator,
    FileExtensionValidator, RegexValidator, MaxValueValidator
)
from django.core.exceptions import ValidationError
from django.utils.text import slugify

from .models import RareCar, UploadedFile, Brand


def unique_slug(model, base: str, slug_field: str = "slug") -> str:
    """Простой уникализатор с суффиксами -2, -3, ..."""
    s = slugify(base) or "brand"
    orig = s
    i = 2
    while model.objects.filter(**{slug_field: s}).exists():
        s = f"{orig}-{i}"
        i += 1
    return s


ALLOWED_EXTS = ["jpg", "jpeg", "png", "webp", "pdf"]
MAX_MB = 5


def validate_max_size(f):
    if f.size > MAX_MB * 1024 * 1024:
        raise ValidationError(f"Файл «{f.name}» слишком большой. Максимум {MAX_MB} МБ.")


class MultiFileInput(forms.ClearableFileInput):
    # Разрешаем множественный выбор
    allow_multiple_selected = True


class MultiFileField(forms.FileField):
    """
    Поле, которое принимает один файл ИЛИ список файлов и
    превращает их в список.
    """
    def to_python(self, data):
        if not data:
            return []
        if isinstance(data, (list, tuple)):
            return list(data)
        return [data]

    def validate(self, data):
        if self.required and not data:
            raise ValidationError(self.error_messages.get("required", "Это поле обязательно."))


class UploadFilesForm(forms.Form):
    files = MultiFileField(
        label="Файлы",
        widget=MultiFileInput(attrs={"multiple": True}),
        required=False,
        help_text=f"Допустимые расширения: {', '.join(ALLOWED_EXTS)}; до {MAX_MB} МБ каждый.",
    )

    def clean_files(self):
        files = (
            self.files.getlist("files")
            or self.files.getlist("files[]")
            or self.files.getlist("file")
        )
        if not files:
            raise ValidationError("Выберите хотя бы один файл.")
        ext_validator = FileExtensionValidator(allowed_extensions=ALLOWED_EXTS)
        for f in files:
            ext_validator(f)
            validate_max_size(f)
        return files


# Валидаторы для формы автомобилей
def validate_no_banned_words(value: str):
    banned = {"тест", "spam", "спам", "demo", "демо"}
    if any(w in value.lower() for w in banned):
        raise ValidationError("Название содержит запрещённые слова.")
    return value


slug_regex = RegexValidator(
    regex=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    message="Слаг должен быть в нижнем регистре, латиница/цифры и дефисы (пример: ferrari-250-gto).",
)


class RareCarForm(forms.ModelForm):
    # Модельные поля с дополнительными валидаторами
    slug = forms.SlugField(
        label="Слаг (URL)",
        max_length=64,
        validators=[slug_regex],
        help_text="например: ferrari-250-gto",
    )
    name = forms.CharField(
        label="Название",
        validators=[MinLengthValidator(3), MaxLengthValidator(100), validate_no_banned_words],
    )
    year = forms.IntegerField(
        label="Год выпуска",
        required=False,
        validators=[MinValueValidator(1886), MaxValueValidator(2100)],
    )
    origin = forms.CharField(label="Страна", required=False)
    short = forms.CharField(
        label="Краткое описание",
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    # ОДНО поле бренда с подсказками (datalist)
    brand_input = forms.CharField(
        label="Бренд",
        required=False,
        widget=forms.TextInput(),  # attrs добавим в __init__
    )

    # Старые «строковые» пути (можно продолжать использовать)
    image1 = forms.CharField(label="Картинка 1 (путь в static или uploads/...)", required=False)
    image2 = forms.CharField(label="Картинка 2 (путь в static или uploads/...)", required=False)
    image3 = forms.CharField(label="Картинка 3 (путь в static или uploads/...)", required=False)

    # Загрузка фото (главное изображение)
    photo = forms.ImageField(label="Фото - главная картинка (загрузка)", required=False)

    # Загрузчики файлов для image1/2/3
    image1_file = forms.ImageField(label="Картинка 1 (загрузка)", required=False)
    image2_file = forms.ImageField(label="Картинка 2 (загрузка)", required=False)
    image3_file = forms.ImageField(label="Картинка 3 (загрузка)", required=False)

    class Meta:
        model = RareCar
        fields = [
            "slug", "name", "year", "origin", "short",
            "tags",
            "image1", "image2", "image3",
            "photo",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Привязка к datalist + подсказка
        self.fields["brand_input"].widget.attrs.setdefault("list", "brand-list")
        self.fields["brand_input"].widget.attrs.setdefault("placeholder", "Начните вводить…")
        # При редактировании — подставим текущее имя бренда
        if getattr(self.instance, "pk", None) and getattr(self.instance, "brand_id", None):
            self.fields["brand_input"].initial = self.instance.brand.name

    def clean_slug(self):
        s = self.cleaned_data["slug"].strip().lower()
        slug_regex(s)
        return s

    def _save_to_media(self, f) -> str:
        """
        Сохраняем файл в MEDIA:
        uploads/YYYY/MM/DD/<uuid>.<ext> и возвращаем относительный путь.
        """
        _, ext = os.path.splitext(f.name)
        ext = ext.lower()
        ymd = timezone.now().strftime("%Y/%m/%d")
        path = f"uploads/{ymd}/{uuid.uuid4().hex}{ext}"
        default_storage.save(path, f)
        return path

    def save(self, commit=True):
        """
        Единый save:
        - если присланы image1_file/2/3 — сохраняем их в MEDIA и пишем относительный путь в image1/2/3
        - бренд берём из brand_input: создаём/находим Brand и проставляем в obj.brand
        - сохраняем объект + M2M
        """
        obj = super().save(commit=False)

        # Обработка файлов для image1/2/3
        for form_field, model_field in (
            ("image1_file", "image1"),
            ("image2_file", "image2"),
            ("image3_file", "image3"),
        ):
            f = self.files.get(form_field)
            if f:
                setattr(obj, model_field, self._save_to_media(f))

        # Бренд из единственного поля brand_input
        name = (self.cleaned_data.get("brand_input") or "").strip()
        if name:
            brand_obj, _ = Brand.objects.get_or_create(
                name=name,
                defaults={"slug": unique_slug(Brand, name)},
            )
            obj.brand = brand_obj
        # Если поле пустое — при редактировании бренд не трогаем; при создании останется None.

        if commit:
            obj.save()
            self.save_m2m()
        return obj

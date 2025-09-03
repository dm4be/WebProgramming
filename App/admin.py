from django.utils.html import format_html
from django.contrib import admin, messages
from django.db.models import Count, Q 
from .models import RareCar, Brand, Tag, CarProfile
from django.utils import timezone
from django.templatetags.static import static


# ---- Brand & Tag с поиском для autocomplete ----
@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "slug")
    search_fields = ("name", "country", "slug")   # ОБЯЗАТЕЛЬНО для autocomplete

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name", "slug")              # ОБЯЗАТЕЛЬНО для autocomplete
    prepopulated_fields = {"slug": ("name",)}

@admin.register(CarProfile)
class CarProfileAdmin(admin.ModelAdmin):
    list_display = ("car", "engine", "power_hp", "top_speed_kmh", "produced_units")
    search_fields = ("car__name", "engine")

# --- собственный фильтр ---
class HasImagesFilter(admin.SimpleListFilter):
    title = "Картинки"              # заголовок в панели фильтров
    parameter_name = "has_images"   # имя параметра в URL

    def lookups(self, request, model_admin):
        return (
            ("yes", "Есть изображения"),
            ("no",  "Нет изображений"),
        )

    def queryset(self, request, queryset):
        if self.value() == "yes":
            return queryset.filter(
                Q(image1__gt="") | Q(image2__gt="") | Q(image3__gt="")
            )
        if self.value() == "no":
            return queryset.filter(
                Q(image1="") & Q(image2="") & Q(image3="")
            )
        return queryset



@admin.register(RareCar)
class RareCarAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "year",
        "brand",
        "origin",
        "full_name",      # новое поле
        "age",            # новое поле
        "likes", 
        "tags_count",
        "has_images",
        "is_featured",
        "photo_thumb",
    )
    list_display_links = ("name",)
    list_editable = ("year", "origin")
    ordering = ("brand__name", "-year")
    list_filter = ("brand", "origin", "tags", HasImagesFilter, "is_featured")
    search_fields = ("name", "origin", "brand__name", "tags__name")
    filter_horizontal = ("tags",)
    list_select_related = ("brand",)
    prepopulated_fields = {"slug": ("name",)}
    list_per_page = 20
    autocomplete_fields = ("brand", "tags")
    readonly_fields = ("photo_thumb",)


    # секции при редактировании записи
    fieldsets = (
        ("Основная информация", {
            "fields": ("name", "year", "origin", "short"),
        }),
        ("Изображения", {
            "fields": ("image1", "image2", "image3","photo", "photo_thumb"),
        }),
        ("Связи", {
            "fields": ("brand", "tags"),
        }),
        ("Служебное", {
            "fields": ("slug",),
        }),
    )

    # секции при добавлении новой записи
    

    @admin.display(description="Фото")
    def photo_thumb(self, obj):
        # 1) приоритет — image1 (строковый путь до файла в static)
        if obj and obj.image1:
            src = obj.image1.strip()
            # если уже абсолютный или начинается с / — используем как есть
            if src.startswith(("http://", "https://", "/")):
                url = src
            else:
                # иначе собираем URL через static(), как в шаблонах {% static ... %}
                url = static(src)
            return format_html(
                '<img src="{}" style="height:80px;max-width:120px;object-fit:cover;border-radius:6px;">',
                url
            )

        # 2) запасной вариант — загруженное через ImageField фото
        if obj and getattr(obj, "photo", None):
            return format_html(
                '<img src="{}" style="height:80px;max-width:120px;object-fit:cover;border-radius:6px;">',
                obj.photo.url
            )

        return "—"

    def get_readonly_fields(self, request, obj=None):
        base = list(super().get_readonly_fields(request, obj))
        if "photo_thumb" not in base:
            base.append("photo_thumb")
        if obj and "slug" not in base:
            base.append("slug")
        return tuple(base)

    @admin.display(description="Полное имя")
    def full_name(self, obj: RareCar):
        if obj.brand:
            return f"{obj.brand.name} - {obj.name}"
        return obj.name

    @admin.display(description="Возраст (лет)")
    def age(self, obj: RareCar):
        current_year = timezone.now().year
        return current_year - obj.year

    @admin.display(boolean=True, description="Картинки")
    def has_images(self, obj: RareCar):
        return bool(obj.image1 or obj.image2 or obj.image3)

    @admin.display(description="Тегов")
    def tags_count(self, obj: RareCar):
        return getattr(obj, "tags__count", 0)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(Count("tags", distinct=True))
    
      # === Пользовательские действия ===
    @admin.action(description="Добавить тег «Редкие»")
    def action_add_tag_rare(self, request, queryset):
        tag, _ = Tag.objects.get_or_create(slug="rare", defaults={"name": "Редкие"})
        added = 0
        skipped = 0
        for car in queryset:
            if tag in car.tags.all():
                skipped += 1
            else:
                car.tags.add(tag)
                added += 1
        if added:
            self.message_user(request, f"Тег «Редкие» добавлен к {added} объект(ам).", level=messages.SUCCESS)
        if skipped:
            self.message_user(request, f"Пропущено {skipped} объект(ов): тег уже был.", level=messages.WARNING)

    @admin.action(description="Очистить изображения (image1/2/3)")
    def action_clear_images(self, request, queryset):
        updated = queryset.update(image1="", image2="", image3="")
        if updated:
            self.message_user(request, f"Очищены изображения у {updated} объект(ов).", level=messages.SUCCESS)
        else:
            self.message_user(request, "Нечего очищать — выбранные записи не изменились.", level=messages.INFO)

    # подключаю действия
    actions = ("action_add_tag_rare", "action_clear_images")

    class Media:
        css = {
            'all': ('css/admin/admin.css',)
        }
    


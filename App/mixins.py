# App/mixins.py
from django.utils.functional import cached_property
from django.views.generic.list import MultipleObjectMixin

from .models import RareCar, Brand


class CarsDataMixin:
    """
    Общие «данные страницы»: меню, заголовок, пагинация, подсказки брендов.
    Включается в любые CBV.
    """
    title: str | None = None          # можно переопределять в классе
    paginate_by: int = 9              # будет работать в ListView
    include_brand_suggestions = False # включить подсказки брендов в контекст
    page_radius: int = 2   # ← сколько номеров слева/справа от текущего

    @cached_property
    def menu(self):
        return [
            {"url_name": "cars_index", "title": "Главная"},
            {"url_name": "car_add", "title": "Добавить авто"},
            {"url_name": "files_upload", "title": "Загрузка файлов"},
            {"url_name": "about", "title": "О сайте"},
        ]

    def get_title(self):
        """Можно переопределить в наследниках для динамического title."""
        return self.title

    def _page_window(self, paginator, page_obj):
        n = page_obj.number
        start = max(1, n - self.page_radius)
        end = min(paginator.num_pages, n + self.page_radius)
        return range(start, end + 1)
        
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.setdefault("menu", self.menu)
        t = self.get_title()
        if t:
            ctx.setdefault("title", t)
        if getattr(self, "include_brand_suggestions", False):
            ctx.setdefault(
                "brand_suggestions",
                Brand.objects.order_by("name").values_list("name", flat=True)
            )
         # пагинация «умная»
        paginator = ctx.get("paginator")
        page_obj = ctx.get("page_obj")
        if paginator and page_obj:
            ctx["show_pagination"] = paginator.num_pages > 1  # не показывать, если одна страница
            if ctx["show_pagination"]:
                ctx["page_window"] = self._page_window(paginator, page_obj)
        return ctx


class RareCarListMixin(CarsDataMixin, MultipleObjectMixin):
    """
    Общий набор для списков RareCar: модель, имя контекста и
    оптимизированный queryset (select_related/prefetch_related + сортировка).
    """
    model = RareCar
    context_object_name = "cars"

    def get_queryset(self):
        qs = super().get_queryset()
        return (qs
                .select_related("brand")
                .prefetch_related("tags")
                .order_by("name"))


class RareCarDetailMixin(CarsDataMixin):
    """Общие настройки для детальной страницы RareCar."""
    model = RareCar
    context_object_name = "car"
    slug_field = "slug"
    slug_url_kwarg = "slug"

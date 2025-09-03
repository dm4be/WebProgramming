from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import TemplateView, ListView, DetailView
from django.views.generic.edit import FormView, CreateView, UpdateView, DeleteView
from django.contrib import messages
from django.http import JsonResponse
from .mixins import CarsDataMixin, RareCarListMixin, RareCarDetailMixin
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db.models import Count
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.db.models import F

from .models import RareCar, Tag, UploadedFile, Quote, Brand, Like
from .forms import RareCarForm, UploadFilesForm

APP_LABEL = RareCar._meta.app_label  # чтобы не путаться с app_label

class CarsListView(ListView):
    model = RareCar
    template_name = "cars/index.html"   # у тебя уже так
    context_object_name = "cars"
    paginate_by = 6

    def get_queryset(self):
        qs = (RareCar.objects
              .select_related("brand")
              .prefetch_related("tags")
              .order_by("name"))
        tag_slug = self.request.GET.get("tag")
        if tag_slug:
            qs = qs.filter(tags__slug=tag_slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        tag_slug = self.request.GET.get("tag") or ""
        tagsort  = self.request.GET.get("tagsort") or "name"   # name | count

        # список тегов с количеством машин
        tags_qs = Tag.objects.annotate(n=Count("cars"))
        if tagsort == "count":
            tags_qs = tags_qs.order_by("-n", "name")
        else:
            tags_qs = tags_qs.order_by("name")

        ctx.update({
            "tags": tags_qs,
            "active_tag": tag_slug,
            "tag_sort": tagsort,
        })
        return ctx

# Детальная
class CarDetailView(RareCarDetailMixin, DetailView):
    model = RareCar
    template_name = "cars/detail.html"
    context_object_name = "car"
    def get_title(self):
        obj = getattr(self, "object", None)
        return f"{obj.name} — {obj.year}" if obj else None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        car = ctx["car"]
        user = self.request.user
        ctx["like_count"] = getattr(car, "likes", None) if hasattr(car, "likes") else Like.objects.filter(car=car).count()
        ctx["liked_by_me"] = user.is_authenticated and Like.objects.filter(user=user, car=car).exists()
        return ctx

# Оставляем старый код для совместимости, но теперь он не используется
def index(request):
    return redirect('cars_index')

# Список по тегу
class CarsByTagView(RareCarListMixin, ListView):
    template_name = "cars/index.html"
    context_object_name = "cars"
    paginate_by = 6

    def get_queryset(self):
        self.tag = get_object_or_404(Tag, slug=self.kwargs["tag_slug"])
        return (RareCar.objects
                .select_related("brand")
                .prefetch_related("tags")
                .filter(tags__slug=self.tag.slug)
                .order_by("name"))

    def get_title(self):
        return f"Тег: {getattr(self, 'tag', None) and self.tag.name or ''}"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        tagsort = self.request.GET.get("tagsort") or "name"

        # список всех тегов с количеством машин (как в CarsListView)
        tags_qs = Tag.objects.annotate(n=Count("cars"))
        tags_qs = tags_qs.order_by("-n", "name") if tagsort == "count" else tags_qs.order_by("name")

        ctx.update({
            "tags": tags_qs,            # нужно для {% for t in tags %} в cars/index.html
            "active_tag": self.tag.slug,# чтобы подсветить выбранный
            "tag_sort": tagsort,
            "tag": self.tag,            # если где-то используешь {{ tag }}
        })
        return ctx


# Создание
class CarCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = RareCar
    form_class = RareCarForm
    template_name = "cars/suggest_car.html"
    permission_required = "App.add_rarecar" 
    login_url = "login"             # имя url для входа (см. urls)
    redirect_field_name = "next"    # ?next=/куда-вернуться/
    include_brand_suggestions = True  # добавим datalist брендов

    def form_valid(self, form):
        car = form.save()
        messages.success(self.request, "Автомобиль успешно добавлен.")
        return render(self.request, "cars/suggest_result.html", {"car": car})

# Редактирование
class CarUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = RareCar
    form_class = RareCarForm
    template_name = "cars/suggest_car.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    permission_required = "App.change_rarecar"
    login_url = "login"             # имя url для входа (см. urls)
    redirect_field_name = "next"    # ?next=/куда-вернуться/
    include_brand_suggestions = True

    def form_valid(self, form):
        car = form.save()
        messages.success(self.request, "Изменения сохранены.")
        return redirect("car_detail", slug=car.slug)

# Удаление
class CarDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = RareCar
    login_url = "login"             # имя url для входа (см. urls)
    redirect_field_name = "next"    # ?next=/куда-вернуться/
    template_name = "cars/confirm_delete.html"
    slug_field = "slug"
    slug_url_kwarg = "slug"
    success_url = reverse_lazy("cars_index")
    permission_required = "App.delete_rarecar"


# Загрузка файлов (тоже получит меню/тайтл )
class FilesUploadView(CarsDataMixin, FormView):
    form_class = UploadFilesForm
    template_name = "files/upload.html"
    title = "Загрузка файлов"

    def form_valid(self, form):
        saved = []
        for f in form.cleaned_data["files"]:
            obj = UploadedFile(original_name=f.name)
            obj.file.save(f.name, f, save=True)
            saved.append(obj)
        messages.success(self.request, f"Загружено файлов: {len(saved)}.")
        return render(self.request, "files/upload_result.html", {"files": saved})


# Статика-страница
class AboutSiteView(CarsDataMixin, TemplateView):
    template_name = "pages/about.html"
    title = "О сайте"


class CarLikeView(View):
    """
    POST /cars/<slug>/like/  → Тоггл лайка:
      - если лайка не было → ставим (count +1)
      - если уже был      → снимаем (count -1)
    Без JS: после POST делаем редирект обратно на детальную.
    """
    @method_decorator(login_required(login_url=reverse_lazy("login")))
    def post(self, request, slug):
        car = get_object_or_404(RareCar, slug=slug)
        user = request.user

        # попытка поставить лайк
        try:
            Like.objects.create(user=user, car=car)
            # увеличим счётчик, если он есть в модели
            if hasattr(car, "likes"):
                RareCar.objects.filter(pk=car.pk).update(likes=F("likes") + 1)
        except IntegrityError:
            # лайк уже существовал → снимаем
            Like.objects.filter(user=user, car=car).delete()
            if hasattr(car, "likes"):
                RareCar.objects.filter(pk=car.pk, likes__gt=0).update(likes=F("likes") - 1)

        # PRG: редирект назад на детальную
        return redirect(car.get_absolute_url() if hasattr(car, "get_absolute_url") else f"/cars/{slug}/")

class CarFeatureToggleView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = f"{APP_LABEL}.can_feature_car"

    def post(self, request, slug):
        car = get_object_or_404(RareCar, slug=slug)
        car.is_featured = not car.is_featured
        car.save(update_fields=["is_featured"])
        return redirect(reverse("car_detail", kwargs={"slug": car.slug}))




























QUOTES = [
    '',
    
]

ACTIONS = [
    '',
    
]

def celebrity_quotes(request, celebrity_id):
    celebrity = get_object_or_404(Celebrity, id=celebrity_id)
    quotes = celebrity.quotes.all()
    return render(request, 'celebrity_quotes.html', {
        'celebrity': celebrity,
        'quotes': quotes
    })

def random_quote(request):
    quote = random.choice(Quote.objects.all())
    return render(request, 'quote.html', {
        'quote': quote.text,
        'action': quote.action,
        'celebrity': quote.celebrity,
        'image_path': quote.celebrity.image.url
    })

def get_new_quote(request):
    quote = random.choice(Quote.objects.all())
    return JsonResponse({
        'quote': quote.text,
        'action': quote.action,
        'celebrity_name': quote.celebrity.name
    })

def category_quotes(request, category_id):
    category = get_object_or_404(Category, id=category_id)
    quotes = category.quotes.all()
    return render(request, 'category_quotes.html', {
        'category': category,
        'quotes': quotes
    })

def like_quote(request, quote_id):
    quote = get_object_or_404(Quote, id=quote_id)
    quote.likes += 1
    quote.save()
    return JsonResponse({'likes': quote.likes})

def page(request, page_id):
    return render(request, 'page.html', {'page_id': page_id})

def number_view(request, num):
    return HttpResponse(f"Вы передали четное число: {num}")

def old_page_redirect(request):
    return redirect('home')

def error_404_view(request, exception):
    return HttpResponse("Ошибка 404: Страница не найдена", status=404)

def error_500_view(request):
    return HttpResponse("Ошибка 500: Внутренняя ошибка сервера", status=500)

def user_list(request):
    users = [
        {"name": "Алиса", "age": 25, "email": "alice@example.com"},
        {"name": "Боб", "age": 30, "email": "bob@example.com"},
        {"name": "Чарли", "age": 35, "email": "charlie@example.com"},
    ]
    return render(request, "users.html", {"users": users})

# Create your views here.

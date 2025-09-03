# App/templatetags/app_tags.py
from django import template
from django.db.models import Count
from App.models import Tag

register = template.Library()

@register.inclusion_tag("cars/_tags_list.html")
def show_all_tags():
    # показываем только теги, у которых есть машины
    tags = Tag.objects.annotate(total=Count("cars")).filter(total__gt=0).order_by("name")
    return {"tags": tags}

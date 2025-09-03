from django import template
register = template.Library()

@register.filter
def has_group(user, group_name: str) -> bool:
    return user.is_authenticated and user.groups.filter(name=group_name).exists()

@register.filter
def hasperm(user, perm_codename: str) -> bool:
    # пример: "app.add_rarecar" (замени app на твой app_label при необходимости)
    return user.is_authenticated and user.has_perm(perm_codename)

from django import template

register = template.Library()

@register.simple_tag
def users_count(users):
    return len(users)

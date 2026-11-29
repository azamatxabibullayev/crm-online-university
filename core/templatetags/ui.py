from django import template

register = template.Library()


@register.filter
def percent(value):
    if value is None:
        return '—'
    return f'{float(value):.1f}%'


@register.filter
def score(value):
    if value is None:
        return '—'
    return f'{float(value):g}'


@register.filter
def get_item(mapping, key):
    return mapping.get(key)

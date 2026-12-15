from django import template

register = template.Library()


@register.filter
def percent(value):
    if value in (None, ''):
        return '—'
    return f'{float(value):.1f}%'


@register.filter
def score(value):
    if value in (None, ''):
        return '—'
    return f'{float(value):g}'


@register.filter
def get_item(mapping, key):
    return mapping.get(key)


@register.filter
def bar_width(value):
    if value in (None, ''):
        return '0'
    return f'{max(0.0, min(100.0, float(value))):.1f}'

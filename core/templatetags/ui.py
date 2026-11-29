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

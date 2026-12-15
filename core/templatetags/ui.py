import re

from django import template
from django.utils.html import format_html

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


@register.simple_tag
def icon(name, css_class=''):
    if not re.fullmatch(r'[a-z-]+', name):
        return ''
    classes = f'icon {css_class}'.strip()
    return format_html('<svg class="{}" aria-hidden="true" focusable="false"><use href="#i-{}"></use></svg>', classes, name)


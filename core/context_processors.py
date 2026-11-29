from django.urls import reverse

from .navigation import SECTIONS


def navigation(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    sections = []
    for section in SECTIONS.get(user.role, ()):
        links = []
        for link in section.links:
            url = reverse(link.url_name)
            links.append({
                'label': link.label,
                'url': url,
                'active': request.path.startswith(link.prefix or url),
            })
        sections.append({
            'label': section.label,
            'url': links[0]['url'],
            'links': links,
            'active': any(link['active'] for link in links),
        })
    active = next((section for section in sections if section['active']), None)
    return {
        'nav_sections': sections,
        'subnav_links': active['links'] if active and len(active['links']) > 1 else [],
    }

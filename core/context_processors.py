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
            prefix = link.prefix or url
            links.append({
                'label': link.label,
                'url': url,
                'prefix': prefix,
                'active': request.path.startswith(prefix),
            })
        longest = max((len(link['prefix']) for link in links if link['active']), default=0)
        for link in links:
            link['active'] = link['active'] and len(link['prefix']) == longest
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

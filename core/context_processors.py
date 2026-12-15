from django.urls import reverse

from .navigation import SECTIONS

EXTRA_TITLES = (
    ('/profile/', 'Profile'),
    ('/password/', 'Account'),
    ('/notifications/', 'Notifications'),
)

SHORT_LABELS = {'Weekly schedule': 'Schedule', 'My courses': 'Courses'}


def initials(user):
    letters = (user.first_name[:1] + user.last_name[:1]).upper()
    return letters or user.email[:1].upper()


def navigation(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    groups = []
    for section in SECTIONS.get(user.role, ()):
        links = []
        for link in section.links:
            url = reverse(link.url_name)
            prefix = link.prefix or url
            links.append({
                'label': link.label,
                'url': url,
                'prefix': prefix,
                'icon': link.icon,
                'primary': link.primary,
                'short': SHORT_LABELS.get(link.label, link.label),
                'active': request.path.startswith(prefix),
            })
        groups.append({'label': section.label, 'links': links})
    every = [link for group in groups for link in group['links']]
    longest = max((len(link['prefix']) for link in every if link['active']), default=0)
    for link in every:
        link['active'] = link['active'] and len(link['prefix']) == longest
    current = next((link['label'] for link in every if link['active']), '')
    if not current:
        current = next((title for prefix, title in EXTRA_TITLES if request.path.startswith(prefix)), 'Online University')
    seen = set()
    tabs = []
    for link in every:
        if link['primary'] and link['url'] not in seen:
            seen.add(link['url'])
            tabs.append(link)
    return {
        'nav_groups': groups,
        'tab_links': tabs[:4],
        'current_title': current,
        'user_initials': initials(user),
    }

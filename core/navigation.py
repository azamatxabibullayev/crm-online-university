from dataclasses import dataclass

from accounts.roles import Role


@dataclass(frozen=True)
class Link:
    label: str
    url_name: str
    prefix: str = ''


@dataclass(frozen=True)
class Section:
    label: str
    links: tuple


DASHBOARD = Section('Overview', (
    Link('Dashboard', 'dashboard:home', '/dashboard/'),
))

SECTIONS = {
    Role.ADMIN: (DASHBOARD,),
    Role.INSTRUCTOR: (DASHBOARD,),
    Role.STUDENT: (DASHBOARD,),
}

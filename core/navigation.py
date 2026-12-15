from dataclasses import dataclass

from accounts.roles import Role


@dataclass(frozen=True)
class Link:
    label: str
    url_name: str
    prefix: str = ''
    icon: str = 'circle'
    primary: bool = False


@dataclass(frozen=True)
class Section:
    label: str
    links: tuple


DASHBOARD = Section('Overview', (
    Link('Dashboard', 'dashboard:home', '/dashboard/', 'layout-dashboard', True),
))

ANALYTICS = Section('Insights', (
    Link('Analytics', 'analytics:overview', '/analytics/', 'bar-chart'),
))

SECTIONS = {
    Role.ADMIN: (
        DASHBOARD,
        Section('Academics', (
            Link('Programs', 'academics:program_list', icon='layers'),
            Link('Courses', 'academics:course_list', icon='book-open'),
            Link('Terms', 'academics:term_list', icon='calendar-range'),
            Link('Offerings', 'academics:offering_list', icon='library', primary=True),
        )),
        Section('People', (
            Link('Instructors', 'academics:instructor_list', icon='briefcase'),
            Link('Students', 'academics:student_list', icon='graduation-cap', primary=True),
        )),
        Section('Records', (
            Link('Attendance', 'attendance:review', icon='clipboard-check'),
            Link('Grades', 'grades:offering_list', '/manage/grades/', 'award'),
            Link('Requests', 'studentrequests:review_list', '/review/requests/', 'inbox'),
        )),
        Section('Schedule', (
            Link('Weekly schedule', 'schedule:week', '/schedule/', 'calendar', True),
            Link('Class times', 'schedule:slot_list', '/schedule/manage/', 'clock'),
        )),
        ANALYTICS,
    ),
    Role.INSTRUCTOR: (
        DASHBOARD,
        Section('Teaching', (
            Link('My courses', 'academics:teaching_offerings', '/teaching/', 'book-open', True),
            Link('Requests', 'studentrequests:review_list', '/review/requests/', 'inbox', True),
            Link('Weekly schedule', 'schedule:week', '/schedule/', 'calendar', True),
        )),
        ANALYTICS,
    ),
    Role.STUDENT: (
        DASHBOARD,
        Section('Study', (
            Link('My courses', 'academics:my_courses', icon='book-open'),
            Link('Attendance', 'attendance:student_summary', '/study/attendance/', 'clipboard-check', True),
            Link('Grades', 'grades:student_results', '/study/grades/', 'award', True),
            Link('Requests', 'studentrequests:my_list', '/study/requests/', 'inbox'),
            Link('Weekly schedule', 'schedule:week', '/schedule/', 'calendar', True),
        )),
        ANALYTICS,
    ),
}

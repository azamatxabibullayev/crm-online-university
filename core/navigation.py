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

ANALYTICS = Section('Analytics', (
    Link('Analytics', 'analytics:overview', '/analytics/'),
))

SCHEDULE = Section('Schedule', (
    Link('Weekly schedule', 'schedule:week', '/schedule/'),
))

SECTIONS = {
    Role.ADMIN: (
        DASHBOARD,
        Section('Academics', (
            Link('Programs', 'academics:program_list'),
            Link('Courses', 'academics:course_list'),
            Link('Terms', 'academics:term_list'),
            Link('Offerings', 'academics:offering_list'),
        )),
        Section('People', (
            Link('Instructors', 'academics:instructor_list'),
            Link('Students', 'academics:student_list'),
        )),
        Section('Records', (
            Link('Attendance', 'attendance:review'),
            Link('Grades', 'grades:offering_list', '/manage/grades/'),
            Link('Requests', 'studentrequests:review_list', '/review/requests/'),
        )),
        Section('Schedule', (
            Link('Weekly schedule', 'schedule:week', '/schedule/'),
            Link('Class times', 'schedule:slot_list', '/schedule/manage/'),
        )),
        ANALYTICS,
    ),
    Role.INSTRUCTOR: (
        DASHBOARD,
        Section('Teaching', (
            Link('My courses', 'academics:teaching_offerings', '/teaching/'),
            Link('Requests', 'studentrequests:review_list', '/review/requests/'),
        )),
        SCHEDULE,
        ANALYTICS,
    ),
    Role.STUDENT: (
        DASHBOARD,
        Section('Study', (
            Link('My courses', 'academics:my_courses'),
            Link('Attendance', 'attendance:student_summary', '/study/attendance/'),
            Link('Grades', 'grades:student_results', '/study/grades/'),
            Link('Requests', 'studentrequests:my_list', '/study/requests/'),
        )),
        SCHEDULE,
        ANALYTICS,
    ),
}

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
        Section('Attendance', (
            Link('Attendance', 'attendance:review'),
        )),
        Section('Grades', (
            Link('Grades', 'grades:offering_list', '/manage/grades/'),
        )),
        Section('Requests', (
            Link('Requests', 'studentrequests:review_list', '/review/requests/'),
        )),
    ),
    Role.INSTRUCTOR: (
        DASHBOARD,
        Section('Teaching', (
            Link('My courses', 'academics:teaching_offerings', '/teaching/'),
            Link('Requests', 'studentrequests:review_list', '/review/requests/'),
        )),
    ),
    Role.STUDENT: (
        DASHBOARD,
        Section('Study', (
            Link('My courses', 'academics:my_courses'),
            Link('Attendance', 'attendance:student_summary', '/study/attendance/'),
            Link('Grades', 'grades:student_results', '/study/grades/'),
            Link('Requests', 'studentrequests:my_list', '/study/requests/'),
        )),
    ),
}

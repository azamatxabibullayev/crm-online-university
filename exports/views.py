from django.shortcuts import get_object_or_404
from django.views import View

from academics.models import CourseOffering
from accounts.permissions import AdminOrInstructorRequiredMixin
from accounts.roles import Role
from attendance.models import AttendanceRecord, ClassSession
from attendance.selectors import tallies
from grades.services import results_for

from .csvutil import csv_response


class OfferingExportView(AdminOrInstructorRequiredMixin, View):
    http_method_names = ['get']
    suffix = ''

    def get(self, request, offering_pk):
        queryset = CourseOffering.objects.select_related('course', 'term')
        if request.user.role == Role.INSTRUCTOR:
            queryset = queryset.filter(instructor__user=request.user)
        offering = get_object_or_404(queryset, pk=offering_pk)
        enrollments = list(
            offering.enrollments.select_related('student__user', 'student__program').order_by(
                'student__user__last_name', 'student__user__first_name',
            )
        )
        header, rows = self.build(offering, enrollments)
        return csv_response(f'offering-{offering.pk}-{self.suffix}.csv', header, rows)


class StudentsExportView(OfferingExportView):
    suffix = 'students'

    def build(self, offering, enrollments):
        header = ['Student ID', 'Last name', 'First name', 'Email', 'Program']
        rows = [
            [
                enrollment.student.student_number,
                enrollment.student.user.last_name,
                enrollment.student.user.first_name,
                enrollment.student.user.email,
                enrollment.student.program.name,
            ]
            for enrollment in enrollments
        ]
        return header, rows


class AttendanceExportView(OfferingExportView):
    suffix = 'attendance'

    def build(self, offering, enrollments):
        sessions = list(ClassSession.objects.filter(offering=offering).order_by('date'))
        statuses = {
            (record.enrollment_id, record.session_id): record.get_status_display()
            for record in AttendanceRecord.objects.filter(session__offering=offering)
        }
        counts = tallies(offering_ids=[offering.pk])
        header = ['Student ID', 'Last name', 'First name'] + [f'{session.date:%Y-%m-%d}' for session in sessions]
        header += ['Present', 'Late', 'Absent', 'Excused', 'Rate %']
        rows = []
        for enrollment in enrollments:
            tally = counts.get((offering.pk, enrollment.student_id))
            row = [
                enrollment.student.student_number,
                enrollment.student.user.last_name,
                enrollment.student.user.first_name,
            ]
            row += [statuses.get((enrollment.pk, session.pk), '') for session in sessions]
            row += [tally.present, tally.late, tally.absent, tally.excused, tally.rate] if tally else [0, 0, 0, 0, '']
            rows.append(row)
        return header, rows


class GradebookExportView(OfferingExportView):
    suffix = 'gradebook'

    def build(self, offering, enrollments):
        results = results_for(enrollments)
        assessments = list(offering.assessments.all())
        header = ['Student ID', 'Last name', 'First name']
        header += [f'{assessment.title} (max {float(assessment.max_score):g})' for assessment in assessments]
        header += ['Graded work %', 'Overall %', 'Letter']
        rows = []
        for enrollment in enrollments:
            result = results[enrollment.pk]
            row = [
                enrollment.student.student_number,
                enrollment.student.user.last_name,
                enrollment.student.user.first_name,
            ]
            row += [float(score) if score is not None else '' for assessment, score in result.entries]
            row += [result.graded_percent, result.overall_percent, result.letter]
            rows.append(row)
        return header, rows

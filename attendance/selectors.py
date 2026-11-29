from dataclasses import dataclass

from django.db.models import Count, Q

from .models import AttendanceRecord

Status = AttendanceRecord.Status


@dataclass
class Tally:
    present: int = 0
    late: int = 0
    absent: int = 0
    excused: int = 0

    @property
    def attended(self):
        return self.present + self.late

    @property
    def counted(self):
        return self.attended + self.absent

    @property
    def rate(self):
        if not self.counted:
            return None
        return round(100 * self.attended / self.counted, 1)

    def __add__(self, other):
        return Tally(
            self.present + other.present,
            self.late + other.late,
            self.absent + other.absent,
            self.excused + other.excused,
        )


def tallies(offering_ids=None, student_ids=None):
    records = AttendanceRecord.objects.all()
    if offering_ids is not None:
        records = records.filter(enrollment__offering_id__in=offering_ids)
    if student_ids is not None:
        records = records.filter(enrollment__student_id__in=student_ids)
    rows = records.values('enrollment__offering_id', 'enrollment__student_id').annotate(
        present=Count('id', filter=Q(status=Status.PRESENT)),
        late=Count('id', filter=Q(status=Status.LATE)),
        absent=Count('id', filter=Q(status=Status.ABSENT)),
        excused=Count('id', filter=Q(status=Status.EXCUSED)),
    )
    return {
        (row['enrollment__offering_id'], row['enrollment__student_id']): Tally(
            row['present'], row['late'], row['absent'], row['excused'],
        )
        for row in rows
    }


def combined(tally_map):
    total = Tally()
    for tally in tally_map.values():
        total = total + tally
    return total

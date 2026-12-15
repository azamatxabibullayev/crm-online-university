from dataclasses import dataclass

DEFAULT_START_HOUR = 8
DEFAULT_END_HOUR = 18
HOUR_HEIGHT_REM = 4


@dataclass
class Placed:
    slot: object
    top: float
    height: float
    left: float
    width: float


def minutes(value):
    return value.hour * 60 + value.minute


def assign_lanes(slots):
    ordered = sorted(slots, key=lambda slot: (slot.start_time, slot.end_time))
    clusters = []
    for slot in ordered:
        if clusters and minutes(slot.start_time) < clusters[-1]['end']:
            clusters[-1]['slots'].append(slot)
            clusters[-1]['end'] = max(clusters[-1]['end'], minutes(slot.end_time))
        else:
            clusters.append({'slots': [slot], 'end': minutes(slot.end_time)})
    placed = []
    for cluster in clusters:
        lane_ends = []
        assigned = []
        for slot in cluster['slots']:
            start = minutes(slot.start_time)
            for index, end in enumerate(lane_ends):
                if end <= start:
                    lane_ends[index] = minutes(slot.end_time)
                    assigned.append((slot, index))
                    break
            else:
                lane_ends.append(minutes(slot.end_time))
                assigned.append((slot, len(lane_ends) - 1))
        placed.extend((slot, index, len(lane_ends)) for slot, index in assigned)
    return placed


def build_week(slots):
    slots = list(slots)
    first = min((slot.start_time.hour for slot in slots), default=DEFAULT_START_HOUR)
    last = max((slot.end_time.hour + (1 if slot.end_time.minute else 0) for slot in slots), default=DEFAULT_END_HOUR)
    first = min(first, DEFAULT_START_HOUR)
    last = max(last, DEFAULT_END_HOUR)
    span = (last - first) * 60
    weekdays = sorted({slot.weekday for slot in slots} | {0, 1, 2, 3, 4})
    days = []
    for weekday in weekdays:
        placed = [
            Placed(
                slot=slot,
                top=round((minutes(slot.start_time) - first * 60) / span * 100, 2),
                height=round((minutes(slot.end_time) - minutes(slot.start_time)) / span * 100, 2),
                left=round(lane / lanes * 100, 2),
                width=round(100 / lanes, 2),
            )
            for slot, lane, lanes in assign_lanes([slot for slot in slots if slot.weekday == weekday])
        ]
        days.append({'weekday': weekday, 'placed': placed})
    hours = [{'label': f'{hour:02d}:00', 'top': round((hour - first) * 60 / span * 100, 2)} for hour in range(first, last)]
    return {'days': days, 'hours': hours, 'height': (last - first) * HOUR_HEIGHT_REM}

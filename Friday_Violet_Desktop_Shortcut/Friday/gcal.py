"""Read-only Google Calendar through your private iCal link."""
import datetime

import requests

import settings


def items(offset=0):
    import icalendar
    import recurring_ical_events
    url = settings.get("GOOGLE_CALENDAR_ICS")
    if not url:
        raise RuntimeError("no calendar")
    cal = icalendar.Calendar.from_ical(requests.get(url, timeout=15).content)
    day = datetime.date.today() + datetime.timedelta(days=offset)
    out = []
    for ev in recurring_ical_events.of(cal).at(day):
        d = ev["DTSTART"].dt
        if isinstance(d, datetime.datetime):
            out.append((d.replace(tzinfo=None), f"{d.strftime('%I:%M %p').lstrip('0')} {ev.get('SUMMARY', 'Event')}"))
        else:
            out.append((datetime.datetime.combine(d, datetime.time.min), f"all day {ev.get('SUMMARY', 'Event')}"))
    return [t for _, t in sorted(out)]


def agenda(offset=0):
    label = "today" if offset == 0 else "tomorrow"
    its = items(offset)
    if not its:
        return f"Nothing on your calendar {label}."
    return f"You have {len(its)} on {label}: " + "; ".join(its) + "."

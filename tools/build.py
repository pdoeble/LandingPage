#!/usr/bin/env python3
"""Build the landing page for Richard's visit from content.json.

    python tools/build.py          write index.html and visit-<date>.ics
    python tools/build.py --check  compare both files with a fresh build, write nothing (exit 1 on a difference)

Everything editable lives in content.json; the page layout in src/template.html.
Standard library only. Deterministic: the same inputs give the same bytes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content.json"
TEMPLATE = ROOT / "src" / "template.html"
INDEX = ROOT / "index.html"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
ARROW = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
         'stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>')
# Only this zone is supported: the VTIMEZONE block is written into the calendar file so that every client
# places the event correctly, whether or not it knows IANA zone names.
VTIMEZONE = {
    "Europe/Berlin": [
        "BEGIN:VTIMEZONE", "TZID:Europe/Berlin",
        "BEGIN:STANDARD", "DTSTART:19961027T030000", "RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU",
        "TZOFFSETFROM:+0200", "TZOFFSETTO:+0100", "TZNAME:CET", "END:STANDARD",
        "BEGIN:DAYLIGHT", "DTSTART:19810329T020000", "RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU",
        "TZOFFSETFROM:+0100", "TZOFFSETTO:+0200", "TZNAME:CEST", "END:DAYLIGHT",
        "END:VTIMEZONE",
    ],
}
TZ_LABEL = {"Europe/Berlin": ("CET", "CEST")}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_content(path: Path = CONTENT) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_date(value: str) -> dt.date:
    return dt.date.fromisoformat(value)


def parse_time(value: str) -> dt.time:
    hour, minute = value.split(":")
    return dt.time(int(hour), int(minute))


def long_date(day: dt.date) -> str:
    return f"{WEEKDAYS[day.weekday()]}, {day.day} {MONTHS[day.month - 1]} {day.year}"


def is_summer_time(day: dt.date) -> bool:
    """EU rule: summer time from the last Sunday of March to the last Sunday of October."""
    def last_sunday(month: int) -> dt.date:
        last = dt.date(day.year, month + 1, 1) - dt.timedelta(days=1)
        return last - dt.timedelta(days=(last.weekday() + 1) % 7)
    return last_sunday(3) <= day < last_sunday(10)


def tz_label(meeting: dict, day: dt.date) -> str:
    zone = meeting["timezone"]
    if zone not in TZ_LABEL:
        return zone
    standard, summer = TZ_LABEL[zone]
    return summer if is_summer_time(day) else standard


def agenda_times(meeting: dict) -> list[str]:
    """Clock time of every agenda item, counted from the start. Fails if the items do not fill the slot.

    An item with "approx": true starts at about that time and is labelled "approx. HH:MM".
    """
    day = parse_date(meeting["date"])
    start = dt.datetime.combine(day, parse_time(meeting["start"]))
    end = dt.datetime.combine(day, parse_time(meeting["end"]))
    total = sum(int(item["minutes"]) for item in meeting["agenda"])
    if start + dt.timedelta(minutes=total) != end:
        raise ValueError(f"The agenda adds up to {total} minutes; the slot {meeting['start']}-{meeting['end']} does not match")
    labels, cursor = [], start
    for item in meeting["agenda"]:
        labels.append(("approx. " if item.get("approx") else "") + cursor.strftime("%H:%M"))
        cursor += dt.timedelta(minutes=int(item["minutes"]))
    return labels


# ---------------------------------------------------------------- HTML fragments

def render_tiles(projects: list[dict]) -> str:
    parts = []
    for number, project in enumerate(projects, start=1):
        head = (f'<span class="n">Idea {number} · {esc(project["name"])}</span>\n'
                f'      <h3>{esc(project["tagline"])}</h3>\n'
                f'      <p>{esc(project["summary"])}</p>\n'
                f'      <span class="by">{esc(project["by"])}</span>\n')
        style = f'style="--sc:{esc(project["accent"])}"'
        if project.get("url"):
            parts.append(f'    <a class="tile" id="{esc(project["id"])}" {style} href="{esc(project["url"])}">\n      {head}'
                         f'      <span class="cta">Open the page {ARROW}</span>\n    </a>')
        else:
            parts.append(f'    <article class="tile soon" id="{esc(project["id"])}" {style}>\n      {head}'
                         f'      <span class="cta">Page in preparation</span>\n    </article>')
    return "\n".join(parts)


def render_nav(projects: list[dict]) -> str:
    return "".join(f'<a href="#{esc(p["id"])}">{esc(p["name"])}</a>' for p in projects)


def tel_uri(phone: str) -> str:
    """'+49 172 8456611' -> 'tel:+491728456611'. Numbers must be written in international form."""
    digits = re.sub(r"[^\d+]", "", phone)
    if not re.fullmatch(r"\+\d{6,15}", digits):
        raise ValueError(f"Write the phone number in international form, e.g. +49 172 1234567: {phone!r}")
    return "tel:" + digits


def render_avatar(person: dict) -> str:
    photo = person.get("photo")
    if not photo:
        return f'<i aria-hidden="true">{esc(person["initials"])}</i>'
    if not (ROOT / photo).is_file():
        raise ValueError(f"Photo {photo} of {person['name']} is missing")
    return f'<img src="{esc(photo)}" alt="" width="64" height="64" loading="lazy" decoding="async">'


def render_contacts(person: dict) -> str:
    links = []
    if person.get("email"):
        links.append(f'<a href="mailto:{esc(person["email"])}">{esc(person["email"])}</a>')
    if person.get("phone"):
        links.append(f'<a href="{esc(tel_uri(person["phone"]))}">{esc(person["phone"])}</a>')
    if person.get("linkedin"):
        links.append(f'<a href="{esc(person["linkedin"])}" target="_blank" rel="noopener">LinkedIn</a>')
    if person.get("profile"):
        links.append(f'<a href="{esc(person["profile"])}" target="_blank" rel="noopener">University profile</a>')
    if not links:
        return ""
    return '<ul class="contact">' + "".join(f"<li>{link}</li>" for link in links) + "</ul>"


def render_person(person: dict) -> str:
    return (f'      <div class="person">{render_avatar(person)}<div><b>{esc(person["name"])}</b>'
            f'<span>{esc(person["role"])}</span><p>{esc(person["text"])}</p>{render_contacts(person)}</div></div>')


def render_people(groups: list[dict]) -> str:
    parts = []
    for group in groups:
        cards = "\n".join(render_person(p) for p in group["members"])
        parts.append(f'  <h3 class="grp">{esc(group["group"])}</h3>\n  <div class="people">\n{cards}\n  </div>')
    return "\n".join(parts)


def render_agenda(meeting: dict) -> str:
    if meeting.get("time_confirmed"):
        labels = agenda_times(meeting)
    else:
        agenda_times(meeting)  # still validates the durations against the slot
        labels = [f'{int(item["minutes"])} min' for item in meeting["agenda"]]
    return "\n".join(f'      <li><b>{esc(label)}</b><span>{esc(item["item"])}</span></li>'
                     for label, item in zip(labels, meeting["agenda"]))


def time_text(meeting: dict, day: dt.date) -> str:
    if not meeting.get("time_confirmed"):
        return "Time to be confirmed"
    return f'{meeting["start"]}\u2013{meeting["end"]} {tz_label(meeting, day)}'


def location_text(meeting: dict) -> str:
    place = meeting.get("location")
    if not place:
        return "Location to be confirmed"
    if meeting.get("location_confirmed"):
        return place
    return f"{place} · exact meeting point to follow"


def ics_note(meeting: dict) -> str:
    if not meeting.get("time_confirmed"):
        return "The entry is marked tentative until the time is fixed. We will send an update."
    note = "Opens in Outlook, Apple Calendar or Google Calendar."
    if not meeting.get("location_confirmed"):
        note += " We will send the exact meeting point."
    return note


# ---------------------------------------------------------------- calendar file

def ics_escape(text: str) -> str:
    return (text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n"))


def fold(line: str) -> list[bytes]:
    """RFC 5545 line folding: at most 75 octets per line, continuation lines start with one space.
    Splits only between UTF-8 characters."""
    data = line.encode("utf-8")
    out, limit = [], 75
    while len(data) > limit:
        cut = limit
        while cut > 0 and (data[cut] & 0xC0) == 0x80:
            cut -= 1
        out.append(data[:cut])
        data = b" " + data[cut:]
    out.append(data)
    return out


def ics_name(meeting: dict) -> str:
    return f'visit-{meeting["date"]}.ics'


def render_ics(content: dict) -> bytes:
    meeting = content["meeting"]
    zone = meeting["timezone"]
    if zone not in VTIMEZONE:
        raise ValueError(f"Unsupported timezone {zone}: add its VTIMEZONE block to tools/build.py")
    day = parse_date(meeting["date"])
    start = dt.datetime.combine(day, parse_time(meeting["start"]))
    end = dt.datetime.combine(day, parse_time(meeting["end"]))
    stamp = dt.datetime.combine(parse_date(content["updated"]), dt.time(0, 0))
    # The event counts as fixed once the time is; a missing meeting point does not make it tentative.
    confirmed = bool(meeting.get("time_confirmed"))
    if meeting.get("time_confirmed"):
        labels = agenda_times(meeting)
    else:
        labels = [f'{int(item["minutes"])} min' for item in meeting["agenda"]]
    lines = ["Three ideas: " + ", ".join(p["name"] for p in content["projects"]) + ".", ""]
    if not meeting.get("time_confirmed"):
        lines.append("Time to be confirmed; the agenda shows durations.")
    lines.append("Agenda:")
    lines += [f"- {label}  {item['item']}" for label, item in zip(labels, meeting["agenda"])]
    if meeting.get("location") and not meeting.get("location_confirmed"):
        lines += ["", "Exact meeting point to follow."]
    lines += ["", f"Pages: {content['site']['url']}"]
    summary = meeting["summary"] if confirmed else meeting["summary"] + " (tentative)"
    event = [
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//pdoeble//LandingPage//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
        *VTIMEZONE[zone],
        "BEGIN:VEVENT",
        f'UID:visit-{meeting["date"]}@pdoeble.github.io',
        f'DTSTAMP:{stamp.strftime("%Y%m%dT%H%M%SZ")}',
        # Raise meeting.sequence in content.json on every change of time or place, so that calendars
        # which already imported the entry replace it instead of keeping the old one.
        f'SEQUENCE:{int(meeting.get("sequence", 0))}',
        f'DTSTART;TZID={zone}:{start.strftime("%Y%m%dT%H%M%S")}',
        f'DTEND;TZID={zone}:{end.strftime("%Y%m%dT%H%M%S")}',
        f"SUMMARY:{ics_escape(summary)}",
        f"DESCRIPTION:{ics_escape(chr(10).join(lines))}",
    ]
    if meeting.get("location"):
        event.append(f'LOCATION:{ics_escape(meeting["location"])}')
    event += [f'URL:{content["site"]["url"]}',
              f'STATUS:{"CONFIRMED" if confirmed else "TENTATIVE"}',
              "END:VEVENT", "END:VCALENDAR"]
    folded = [piece for line in event for piece in fold(line)]
    return b"\r\n".join(folded) + b"\r\n"


# ---------------------------------------------------------------- page

def render_index(content: dict, template: str) -> bytes:
    meeting, site = content["meeting"], content["site"]
    day = parse_date(meeting["date"])
    greeting = content["greeting"]
    values = {
        "robots": '<meta name="robots" content="noindex, nofollow">\n' if site.get("noindex", True) else "",
        "title": esc(site["title"]),
        "description": esc(site["description"]),
        "nav": render_nav(content["projects"]),
        "kicker": esc(greeting["kicker"]),
        "date_long": esc(long_date(day)),
        "headline": esc(greeting["headline"]),
        "lead": greeting["lead"],  # may carry <b>; written by hand in content.json
        "body": esc(greeting["body"]),
        "signoff": esc(greeting["signoff"]),
        "tiles": render_tiles(content["projects"]),
        "people_intro": esc(content["people_intro"]),
        "people": render_people(content["people"]),
        "agenda_intro": esc(meeting["agenda_intro"]),
        "time_text": esc(time_text(meeting, day)),
        "location_text": esc(location_text(meeting)),
        "ics_name": esc(ics_name(meeting)),
        "ics_note": esc(ics_note(meeting)),
        "agenda": render_agenda(meeting),
        "site_url": esc(site["url"]),
        "site_url_text": esc(re.sub(r"^https?://", "", site["url"]).rstrip("/")),
        "updated": esc(long_date(parse_date(content["updated"]))),
    }
    page = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], template)
    leftover = re.findall(r"\{\{\w+\}\}", page)
    if leftover:
        raise ValueError(f"Unresolved tokens: {leftover}")
    return page.encode("utf-8")


def render(content: dict, template: str | None = None) -> tuple[bytes, bytes, str]:
    template = TEMPLATE.read_text(encoding="utf-8") if template is None else template
    return render_index(content, template), render_ics(content), ics_name(content["meeting"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="compare with the files on disk, write nothing")
    args = parser.parse_args(argv)
    index, ics, name = render(load_content())
    targets = {INDEX: index, ROOT / name: ics}
    if args.check:
        stale = [p.name for p, data in targets.items() if not p.exists() or p.read_bytes() != data]
        if stale:
            print("Out of date: " + ", ".join(stale) + ". Run python tools/build.py")
            return 1
        print(f"index.html and {name} are up to date")
        return 0
    for path, data in targets.items():
        path.write_bytes(data)
        print(f"wrote {path.relative_to(ROOT)} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

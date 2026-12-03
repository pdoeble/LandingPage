"""Checks for the landing page build: python -m unittest discover -s tests -v"""
from __future__ import annotations

import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.content = build.load_content()
        cls.index, cls.ics, cls.ics_name = build.render(cls.content)
        cls.html = cls.index.decode("utf-8")
        cls.cal = cls.ics.decode("utf-8")

    def test_build_is_deterministic(self) -> None:
        self.assertEqual(build.render(self.content)[:2], (self.index, self.ics))

    def test_files_on_disk_are_current(self) -> None:
        self.assertEqual((ROOT / "index.html").read_bytes(), self.index, "run python tools/build.py")
        self.assertEqual((ROOT / self.ics_name).read_bytes(), self.ics, "run python tools/build.py")

    def test_no_unresolved_tokens(self) -> None:
        self.assertIsNone(re.search(r"\{\{\w+\}\}", self.html))

    def test_page_is_self_contained_and_hidden_from_search(self) -> None:
        self.assertIn('<meta name="robots" content="noindex, nofollow">', self.html)
        self.assertNotIn("<script", self.html)
        self.assertNotIn('<link rel="stylesheet"', self.html)
        # Nothing is loaded from elsewhere: every src is a file of this repository.
        for src in re.findall(r"""src=["']([^"']+)""", self.html):
            self.assertFalse(re.match(r"(?:https?:)?//", src), src)
            self.assertTrue((ROOT / src).is_file(), src)
        # Every outbound link comes from content.json.
        links = re.findall(r"""href=["'](https?://[^"']+)""", self.html)
        allowed = {p["url"] for p in self.content["projects"] if p.get("url")} | {self.content["site"]["url"]}
        for member in self.members():
            allowed |= {member[k] for k in ("linkedin", "profile") if member.get(k)}
        self.assertEqual(set(links) - allowed, set())

    @classmethod
    def members(cls) -> list[dict]:
        return [m for group in cls.content["people"] for m in group["members"]]

    def test_every_person_has_a_card_with_contacts(self) -> None:
        for member in self.members():
            self.assertIn(f'<b>{member["name"]}</b>', self.html)
            if member.get("photo"):
                self.assertIn(f'<img src="{member["photo"]}"', self.html)
            if member.get("email"):
                self.assertIn(f'href="mailto:{member["email"]}"', self.html)
            if member.get("phone"):
                uri = build.tel_uri(member["phone"])
                self.assertRegex(uri, r"^tel:\+\d+$")
                self.assertIn(f'href="{uri}"', self.html)
        for group in self.content["people"]:
            self.assertIn(f'<h3 class="grp">{group["group"]}</h3>', self.html)

    def test_phone_numbers_must_be_international(self) -> None:
        self.assertEqual(build.tel_uri("+49 172 8456611"), "tel:+491728456611")
        with self.assertRaises(ValueError):
            build.tel_uri("0172 8456611")

    def test_missing_photo_fails_the_build(self) -> None:
        content = copy.deepcopy(self.content)
        content["people"][0]["members"][0]["photo"] = "img/does-not-exist.jpg"
        with self.assertRaises(ValueError):
            build.render(content)

    def test_every_project_has_a_tile(self) -> None:
        for project in self.content["projects"]:
            self.assertIn(f'id="{project["id"]}"', self.html)
            if project.get("url"):
                self.assertIn(f'href="{project["url"]}"', self.html)
            else:
                self.assertIn("Page in preparation", self.html)

    def test_calendar_file_is_linked_and_well_formed(self) -> None:
        self.assertIn(f'href="{self.ics_name}"', self.html)
        self.assertTrue(self.cal.startswith("BEGIN:VCALENDAR\r\n"))
        self.assertTrue(self.cal.endswith("END:VCALENDAR\r\n"))
        self.assertIn("BEGIN:VTIMEZONE\r\nTZID:Europe/Berlin", self.cal)
        self.assertIn("DTSTART;TZID=Europe/Berlin:20261209T", self.cal)
        for line in self.ics.split(b"\r\n"):
            self.assertLessEqual(len(line), 75, line)
        self.assertNotIn("\n", self.cal.replace("\r\n", ""))

    def test_unconfirmed_time_is_visible_and_tentative(self) -> None:
        content = copy.deepcopy(self.content)
        content["meeting"].update({"time_confirmed": False, "location_confirmed": False, "location": ""})
        html, ics, _ = build.render(content)
        self.assertIn("Time to be confirmed", html.decode())
        self.assertIn("Location to be confirmed", html.decode())
        cal = ics.decode().replace("\r\n ", "")  # unfold
        self.assertIn("STATUS:TENTATIVE", cal)
        self.assertIn("(tentative)", cal)

    def test_confirmed_time_with_open_meeting_point(self) -> None:
        content = copy.deepcopy(self.content)
        content["meeting"].update({"time_confirmed": True, "location_confirmed": False,
                                   "location": "Hochschule Esslingen"})
        html, ics, _ = build.render(content)
        self.assertIn("Hochschule Esslingen · exact meeting point to follow", html.decode())
        cal = ics.decode().replace("\r\n ", "")
        self.assertIn("STATUS:CONFIRMED", cal)
        self.assertIn("LOCATION:Hochschule Esslingen", cal)
        self.assertIn("Exact meeting point to follow.", cal)
        self.assertNotIn("(tentative)", cal)

    def test_calendar_entry_carries_the_sequence(self) -> None:
        self.assertIn(f'SEQUENCE:{self.content["meeting"].get("sequence", 0)}\r\n', self.cal)

    def test_confirmed_time_gives_clock_times(self) -> None:
        content = copy.deepcopy(self.content)
        total = sum(item["minutes"] for item in content["meeting"]["agenda"])
        content["meeting"].update({"time_confirmed": True, "location_confirmed": True,
                                   "location": "Hochschule Esslingen, Building X, Room 1",
                                   "start": "10:00", "end": f"{10 + total // 60:02d}:{total % 60:02d}"})
        html, ics, _ = build.render(content)
        text = html.decode()
        self.assertIn(f"10:00–{content['meeting']['end']} CET", text)
        self.assertIn("<b>10:00</b>", text)
        self.assertIn("Hochschule Esslingen, Building X, Room 1", text)
        self.assertIn("STATUS:CONFIRMED", ics.decode())
        self.assertIn("LOCATION:Hochschule Esslingen\\, Building X\\, Room 1", ics.decode())
        self.assertNotIn("(tentative)", ics.decode())

    def test_approximate_start_is_labelled(self) -> None:
        content = copy.deepcopy(self.content)
        content["meeting"].update({"time_confirmed": True, "start": "10:00", "end": "11:00",
                                   "agenda": [{"minutes": 30, "item": "Talk"},
                                              {"minutes": 30, "approx": True, "item": "Tour"}]})
        html, ics, _ = build.render(content)
        self.assertIn("<b>10:00</b><span>Talk</span>", html.decode())
        self.assertIn("<b>approx. 10:30</b><span>Tour</span>", html.decode())
        self.assertIn("- approx. 10:30  Tour", ics.decode().replace("\r\n ", ""))

    def test_agenda_must_fill_the_slot(self) -> None:
        content = copy.deepcopy(self.content)
        content["meeting"]["agenda"][0]["minutes"] += 5
        with self.assertRaises(ValueError):
            build.render(content)

    def test_summer_time_label(self) -> None:
        content = copy.deepcopy(self.content)
        content["meeting"].update({"time_confirmed": True, "date": "2027-06-09"})
        self.assertIn("CEST", build.render(content)[0].decode())

    def test_folding_keeps_utf8_characters_whole(self) -> None:
        line = "DESCRIPTION:" + "ä" * 60
        pieces = build.fold(line)
        self.assertTrue(all(len(p) <= 75 for p in pieces))
        self.assertEqual(b"".join(p[1:] if i else p for i, p in enumerate(pieces)).decode("utf-8"), line)

    def test_content_json_is_valid(self) -> None:
        json.loads((ROOT / "content.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

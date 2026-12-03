# Landing Page · three ideas for Richard Levy

One static page for Richard Levy's visit on Wednesday, 9 December 2026: a greeting, three tiles that open the project pages, the people he will meet with photo and contact details, the plan for the day, and a calendar file to download. Built from `content.json`, published with GitHub Pages.

| | |
| --- | --- |
| Address | <https://pdoeble.github.io/LandingPage/>, online since 3 December 2026 |
| Pages linked | TimeAttackr <https://pdoeble.github.io/timeattackr/> · LOAD-ENCODE-AI <https://pdoeble.github.io/Load-Encode-AI-Page/> · MICROTUBES <https://pdoeble.github.io/Microtubes-Page/> |
| Editable content | `content.json` |
| Layout | `src/template.html` |
| Portraits | `img/<name>.jpg`, 192 × 192 px |
| Built files | `index.html`, `visit-2026-12-09.ics` (committed, served as they are) |

## Edit, build, check

Python 3.10 or newer, no packages.

```powershell
python tools/build.py            # write index.html and the .ics from content.json
python tools/build.py --check    # are the built files current? exit code 1 if not
python -m unittest discover -s tests -v
```

Open `index.html` in a browser to review. Then commit `content.json` together with the built files. Every push to `main` is online about a minute later.

### Fields

- `meeting.start`, `meeting.end`, `meeting.time_confirmed`: until `time_confirmed` is `true` the page shows "Time to be confirmed", the agenda shows durations and the calendar entry is tentative. The durations must add up to the slot; the build refuses otherwise. An agenda item with `"approx": true` is shown as "approx. 14:15".
- `meeting.location`, `meeting.location_confirmed`: with a place but `location_confirmed: false` the page reads "<place> · exact meeting point to follow". Without a place it reads "Location to be confirmed".
- `meeting.sequence`: raise it by one whenever time or place change. Calendars that already imported the file then replace the old entry.
- `projects`: one tile per project page. With `url: null` the tile says "Page in preparation".
- `people`: groups (`group`, `members`). Per person `initials`, `name`, `role`, `text`, and optionally `photo` (a file under `img/`), `email`, `phone` (international form, e.g. `+49 172 1234567`), `linkedin`, `profile`. Empty fields are left out of the card; a person without a photo gets the initials.
- `greeting`: `lead` may contain `<b>`; everything else is plain text and escaped by the build.
- `updated`: date of the last content change; shown in the footer and used as the calendar stamp.

### Portraits

The photos of Philip Döbler, Marc Wodischek, Tim Martini, Michael Auerbach and Franz Berndt are taken from the profile pictures of the BMFTR proposal folder, Daniel Zenneck's from the Rennstall Esslingen team photos, cropped the same way: square, head and shoulders, face centred, room above the head for the round frame. Philip released photos and contact details for this page on 3 December 2026. A new portrait: square crop, scaled to 192 × 192 px, JPEG, saved as `img/<first>-<last>.jpg`.

## Publishing settings

Public repository, GitHub Pages from `main`, folder `/`. The page carries `noindex`; whoever has the address can read it, including the contact details.

```powershell
gh api repos/pdoeble/LandingPage/pages --jq ".status + ' ' + .html_url"   # state of the site
gh api -X DELETE repos/pdoeble/LandingPage/pages                          # take the site down
```

Taking the site down or making the repository private again does not remove what is in the Git history or what was copied in the meantime.

## Cross-links

Each project page links back here and to the other two:

- TimeAttackr: header navigation in `src/canvas/document.html` of `pdoeble/TimeAttackrFiles`, published with `tools/publish_site.py --push`.
- LOAD-ENCODE-AI: header in `src/document.html` of `pdoeble/Load-Encode-AI`, published with `tools/publish_page.py --push` (`--allow-draft` while the edition is a draft).
- MICROTUBES: header of `pdoeble/Microtubes-Page`, maintained in that page's own sources.

## Calendar file

`visit-<date>.ics` is one event in `Europe/Berlin` with its own `VTIMEZONE` block, the agenda in the description, the place and the page address. `STATUS` is `TENTATIVE` until the time is confirmed and `CONFIRMED` afterwards; an open meeting point does not make it tentative but is noted in the description. Lines are folded at 75 octets as the standard requires.

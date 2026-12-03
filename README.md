# Landing Page · three ideas for Richard Levy

One static page for Richard Levy's visit on Wednesday, 9 December 2026: a greeting, three tiles that open the project pages, who he will meet, the agenda, and a calendar file to download. Built from `content.json`, published with GitHub Pages.

| | |
| --- | --- |
| Address | <https://pdoeble.github.io/LandingPage/> (live once the repository is public and Pages is on, see below) |
| Pages linked | TimeAttackr <https://pdoeble.github.io/timeattackr/> · LOAD-ENCODE-AI <https://pdoeble.github.io/Load-Encode-AI-Page/> · Polymer Microtubes (address to follow) |
| Editable content | `content.json` |
| Layout | `src/template.html` |
| Built files | `index.html`, `visit-2026-12-09.ics` (committed, served as they are) |

## Edit, build, check

Python 3.10 or newer, no packages.

```powershell
python tools/build.py            # write index.html and the .ics from content.json
python tools/build.py --check    # are the built files current? exit code 1 if not
python -m unittest discover -s tests -v
```

Open `index.html` in a browser to review. Then commit `content.json` together with the built files.

### What to fill in before the link goes out

- `meeting.start`, `meeting.end`, `meeting.time_confirmed`: the page shows "Time to be confirmed" and the calendar entry is marked tentative until `time_confirmed` is `true`. The agenda then shows durations instead of clock times. The durations must add up to the slot; the build refuses otherwise.
- `meeting.location`, `meeting.location_confirmed`: same mechanism for the place.
- `projects[2].url`: the Microtubes page. While it is `null`, the tile says "Page in preparation". The other two project pages link to `#microtubes` on this page until the address exists.
- `people`: the hosts. Add a person per entry (`initials`, `name`, `role`, `text`). Only say what is already public on the linked pages or released for this page.
- `greeting`: `lead` may contain `<b>`; everything else is plain text and escaped by the build.
- `updated`: date of the last content change; it is shown in the footer and used as the calendar stamp.

## Publish

The repository was created private. GitHub Pages in the Free plan serves only public repositories, so the page goes live in two steps, both on Philip's say-so:

```powershell
gh repo edit pdoeble/LandingPage --visibility public --accept-visibility-change-consequences
gh api -X POST repos/pdoeble/LandingPage/pages -f build_type=legacy -f "source[branch]=main" -f "source[path]=/"
```

After that every push to `main` is online about a minute later. Check with `gh api repos/pdoeble/LandingPage/pages --jq .html_url`. The page carries `noindex`; whoever has the address can read it.

To take it down: `gh api -X DELETE repos/pdoeble/LandingPage/pages`, or make the repository private again.

## Cross-links

Each project page links back here and to the other two:

- TimeAttackr: header navigation in `src/canvas/document.html` of `pdoeble/TimeAttackrFiles`, published with `tools/publish_site.py --push`.
- LOAD-ENCODE-AI: header in `src/document.html` of `pdoeble/Load-Encode-AI`, published with `tools/publish_page.py --push` (`--allow-draft` while the edition is a draft).
- Polymer Microtubes: to be added by the page's own repository once it exists.

## Calendar file

`visit-<date>.ics` is one event in `Europe/Berlin` with its own `VTIMEZONE` block, the agenda in the description, and the page address. `STATUS` is `TENTATIVE` until time and place are confirmed, `CONFIRMED` afterwards. Lines are folded at 75 octets as the standard requires.

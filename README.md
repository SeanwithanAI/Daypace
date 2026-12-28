# Daypace

A day planner in one HTML file. It fits tasks around meetings, adds breaks, and reschedules when something changes. There is no server and no tracking, and tasks stay in the browser.

## Use it

Download `daypace.html` and open it in Edge, Chrome or Firefox. Tasks are saved in that browser, not in this repository. Use Settings, Save a backup before switching versions.

## Change it

| Path | What it is |
|---|---|
| `src/core.js` | Scheduling, time off, lunch moves, calendar file import and export |
| `src/ui.js` | Pages, dialogs, timer, Outlook sync, version list |
| `src/style.css` | Appearance, light and dark |
| `build.py` | Combines `src` and the font into `daypace.html` |
| `test/test.py` | Browser tests (Python with Playwright and Chromium) |

Edit the files in `src`, then run `python3 build.py`. Don't edit `daypace.html` directly, because the build replaces it. To test, run `python3 test/test.py`.

## Versions

Versions are named by date and revision, like `12/28/2026 mk7`. Numbering restarts at mk1 each day. Add each version to the top of `VERSIONS` in `src/ui.js`. Each version has its own commit, named after it. The history starts at mk3.

## Outlook sync

Live sync needs an https address (or localhost) and a Microsoft Entra app registration with the delegated `Calendars.ReadBasic` permission. The client and tenant IDs are entered in the app, not stored here. Importing a calendar file works without any of this.

## Keep out of this repository

Don't commit backups or calendar files, since they contain real tasks and meetings. `.gitignore` skips `.ics` files and Daypace backups.

## Font license

Atkinson Hyperlegible Next is under the SIL Open Font License 1.1. See `fonts/OFL.txt`.

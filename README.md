# Daypace

A day planner in one HTML file. It fits your tasks around meetings, adds breaks, and reschedules when something changes. There is no server and no tracking, and your tasks stay in your browser.

**Current version:** 12/28/2026 mk8

![Today page: the current task with a time bar on the left, and the day's schedule with breaks and meetings on the right](docs/images/today.png)

## Get started

1. Download `daypace.html` and open it in Edge, Chrome or Firefox.
2. In **Settings**, set your work hours, lunch and break lengths.
3. Type a task in the box at the top, like `Update switch list 45m by Fri !high #Network`.

The box understands a length (`45m`, `1h30m`), a due date (`by Fri`, `by 1/15`), a priority (`!high`, `!low`) and a project (`#Name`).

## What it does

| Feature | How it works |
|---|---|
| Planning | Work due today goes first, then high priority, then the nearest due date. High priority never makes another task miss a due date it could have met. Long tasks are split into stretches. |
| Breaks | 10 minutes after up to 45 minutes of work, and a longer one after every third stretch. All adjustable. |
| Changing times | Use − and + on a task, or +5 and +15 while the timer runs. Everything after it shifts. |
| Blocking time | Drag across the day, or press **Block time**. Tasks move later or to the next day. |
| Lunch | If a meeting overlaps lunch, lunch moves after it, or before it. The limit is 3 hours later or 2 hours earlier. |
| Time off | Whole days or part of a day. Tasks due while you're away are planned for before you leave, if they fit. |
| Projects | Notes, dated updates, progress, and numbered steps. Each step waits for the one before it. |
| Sorting | Sort a project's list by priority, due date or planned order. This doesn't change the schedule. |
| Estimates | After three timed tasks of one type, it compares your estimates with your actual times. |

## Pictures

These use made-up tasks.

**Week.** Tasks fill the open time around meetings and skip the day off. On the first day, lunch moved because a meeting overlapped it.

![Week page with five days of tasks, breaks, meetings, lunch and a day off](docs/images/week.png)

**Projects.** Numbered steps, notes and dated updates. The project with the nearest due date is at the top of the list.

![Project page with three numbered steps, project notes and progress updates](docs/images/project.png)

**Dark colors.** It matches your computer, or you can choose in Settings.

![Today page in dark colors](docs/images/today-dark.png)

**Narrow screens.** The layout fits a phone-size window.

<img src="docs/images/phone.png" alt="Today page in a phone-size window" width="300">

## Outlook and Copilot

| Option | What it needs |
|---|---|
| Import a calendar file (`.ics`) | Nothing. It's a snapshot, so import again when meetings change. |
| Copy a request to Copilot and paste the answer back | Access to Copilot. You review the answer before it's used. |
| Live Outlook sync, read-only | An https address (or localhost) and a Microsoft Entra app registration with the delegated `Calendars.ReadBasic` permission. |

Live sync has been tested only against a simulated Microsoft server, not a real account. The client and tenant IDs are entered in the app and aren't stored in this repository.

## Your data

- Tasks are saved unencrypted in the browser you use, not in this repository.
- Clearing browser data can erase them. Use **Settings, Save a backup** regularly.
- Before switching versions, save a backup. Then use only the newest version, because an older one can overwrite newer details.
- Don't commit backups or calendar files. They contain real tasks and meetings. `.gitignore` skips `.ics` files and Daypace backups.

## Change it

| Path | What it is |
|---|---|
| `src/core.js` | Scheduling, time off, lunch moves, calendar import and export |
| `src/ui.js` | Pages, dialogs, timer, Outlook sync, version list |
| `src/style.css` | Appearance, light and dark |
| `build.py` | Combines `src` and the font into `daypace.html` |
| `test/test.py` | Browser tests |
| `docs/screenshots.py` | Retakes the pictures in this README, using made-up tasks |

Edit the files in `src`, not `daypace.html`, because the build replaces it. The build needs only Python 3. The tests also need Playwright for Python with its Chromium browser.

```
python3 build.py
python3 test/test.py
```

### Release a new version

1. Add the version and a short description to the top of `VERSIONS` in `src/ui.js`.
2. Update the version check in `test/test.py`.
3. Build, then run the tests.
4. Update **Current version** and the table below.
5. If the look changed, run `python3 docs/screenshots.py` to retake the pictures.
6. Commit with the version name first, like `12/28/2026 mk7: Added time off`.

Versions are named by date and revision. Numbering restarts at mk1 each day.

## Versions

| Version | What changed |
|---|---|
| 12/28/2026 mk8 | High priority and the nearest due dates are scheduled soonest. Project list sorted by due date |
| 12/28/2026 mk7 | Time off, for whole days or part of a day |
| 12/28/2026 mk6 | Lunch moves around meetings that overlap it |
| 12/28/2026 mk5 | Sorting in projects and No project. Fixed lowercase day names |
| 12/28/2026 mk4 | Step 1, Step 2, Step 3 and so on, with any number of tasks in each |
| 12/28/2026 mk3 | Technical as a type of work. Version names |
| 12/28/2026 mk2 | Ordered first steps in projects (not in this history) |
| 12/28/2026 mk1 | First version (not in this history) |

## Font license

Atkinson Hyperlegible Next is under the SIL Open Font License 1.1. See `fonts/OFL.txt`.

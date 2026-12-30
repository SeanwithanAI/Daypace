<div align="center">

# Daypace

**Day Planner: fits your tasks around your meetings, adds breaks, and reshuffles when the day changes**

![Version](https://img.shields.io/badge/version-2026--12--30%20mk2-2F43C9)
![Single file](https://img.shields.io/badge/single%20file-HTML-1A2145)
![No account needed](https://img.shields.io/badge/no%20sign--up-required-334155)
![Dependencies](https://img.shields.io/badge/dependencies-none-16a34a)

**[▶ Open it online](https://seanwithanai.github.io/Daypace/)** · nothing to install · your data stays on your device

*by SeanwithanAI*

</div>

![Today: the task you're working on with a shrinking time bar, next to the day's schedule with breaks and meetings](docs/screenshots/today.png)

---

## Overview

Daypace plans your day for you. Add a task with how long it takes and when it's due, and it finds a spot between your meetings, with breaks built in. When a meeting appears or a task runs long, everything after it moves, and a message tells you what moved. It's all in one HTML file, with nothing to install and no sign-up.

## Features

- **One thing at a time.** The Today page shows a single task to work on, with a time bar that shrinks as you go.
- **Done for now or Finished.** Stop partway through a long task and it logs your time, keeps what's left, and plans it for later today or another day.
- **A schedule that fixes itself.** Change a task's length, block time or finish early, and the rest of the day and week shifts. **Undo** puts it back.
- **Important work first.** Work due today comes first, then high priority, then the nearest due date. High priority never makes another task miss a due date it could have met.
- **Breaks built in.** By default, 10 minutes after up to 45 minutes of work, and 20 minutes after every third stretch. Change any of it in Settings.
- **Block time.** Drag across the day for a meeting, or press **Block next 30 min** when something comes up. **I got interrupted** pauses your timer and makes room.
- **Repeating blocks.** Block time every workday or every week. When you move one, choose just that day or every time.
- **Lunch that moves.** If a meeting overlaps lunch, lunch moves to right after it, or right before it (up to 3 hours later or 2 hours earlier).
- **In person or at home.** Mark a task or a whole project **In person** or **At home**, and it's only planned for days you're in that place. If in-person work has no day on site, Daypace suggests the best day to go in, so one trip covers it.
- **Log work you already did.** Did something earlier than planned? Log it to a task or project, and it leaves the rest of your day.
- **Repeating tasks.** Every workday, week, month and so on. Finish one and it comes back next time.
- **Time off.** Whole days or part of a day. Tasks due while you're away are planned for before you leave, and it tells you if they won't fit.
- **Projects with steps.** Step 1, Step 2, Step 3 and so on, with any number of tasks in each. Each step waits for the one before it. Projects also have notes, dated updates and a progress bar.
- **Late warnings.** You're told when something won't be finished by its due date, while there's still time to act.
- **Learns your pace.** After three timed tasks of the same type, it compares your estimates with your actual times and suggests a better length.
- **Quick add.** Type `Update switch list 45m by Fri !high #Network` for the length, due date, priority and project in one line. Add `@inperson` or `@home` for the place, or `every workday` or `every week` to repeat it.
- **Works with Outlook.** Import a calendar file, or connect live with your Microsoft 365 admin's approval. See [Outlook and Copilot](#outlook-and-copilot).
- **Help from Copilot.** Copy a ready-made request, paste the answer back, and review it before anything changes.
- **Pictures on tasks.** Add photos, or paste or drop a screenshot. They show while you work on the task and are included in backups.
- **Backup reminders.** Every 2 hours, if something has changed since your last backup. Change how often in Settings, or turn it off.
- **Light, dark or automatic** colors, and a layout that fits a phone.
- **Private by design.** No account, no tracking, no ads. The page contacts nothing unless you turn on live Outlook sync, and then only Microsoft.

## Screenshots

| Week | Project |
|---|---|
| ![Week: tasks around meetings, a lunch that moved for a meeting, and a day off](docs/screenshots/week.png) | ![Project: numbered steps, notes and dated updates, with projects listed by due date](docs/screenshots/project.png) |

| Dark | On a phone |
|---|---|
| ![Today in dark colors](docs/screenshots/today-dark.png) | <img src="docs/screenshots/phone.png" alt="Today in a phone-size window" width="260"> |

<sub>Screenshots use made-up tasks.</sub>

## Getting started

1. Open the [web link](https://seanwithanai.github.io/Daypace/), or download `daypace.html` and open it in your browser.
2. In **Settings**, set your work hours, lunch and break lengths.
3. Type your first task in the box at the top, or press **Try it with sample tasks**.
4. Press **Start** on the task it suggests.

## Opening it on your devices

**Easiest: the web link.** Open **[seanwithanai.github.io/Daypace](https://seanwithanai.github.io/Daypace/)** on any phone, tablet or computer. It's this same app, served by GitHub, and it always has the newest version. Your tasks are saved in that browser on that device and aren't sent to GitHub.

**Your own copy.** Open `daypace.html` in the file list above and use the **Download raw file** button (↓). Keep it somewhere permanent, then double-click it. Always open the same file in the same browser.

**Moving to another device, or from a downloaded file to the web link:** each one keeps its own data. In the old one, use **Settings → Save a backup**. In the new one, use **Settings → Restore a backup**.

## Outlook and Copilot

| Option | What it needs |
|---|---|
| **Import a calendar file** (`.ics`) | Nothing. It's a snapshot, so import again when your meetings change. |
| **Copilot, by copy and paste** | Access to Copilot. It can estimate tasks, or list your meetings if it can read your calendar. |
| **Live Outlook sync** (read-only) | A Microsoft Entra app registration with the delegated `Calendars.ReadBasic` permission, and Daypace opened from an https address such as the web link. |

Live sync has only been tested against a simulated Microsoft server so far, not a real account. The client and tenant IDs are entered in the app and never stored in this repo.

## Where your data is stored

In the browser you use, on that device only, pictures included. It isn't encrypted, and clearing your browser's data erases it. Daypace reminds you to save a backup every 2 hours if something has changed.

Pictures are shrunk to 2,000 pixels on the longest side and saved as JPEG, which also removes hidden details like the location a photo was taken.

Backups and calendar files hold your real tasks, pictures and meetings, so don't add them to this repo. `.gitignore` skips `.ics` files and Daypace backups.

## Building from source

| Path | What it is |
|---|---|
| `src/` | The scheduler (`core.js`), the pages (`ui.js`) and the styles (`style.css`) |
| `build.py` | Combines them into `daypace.html` and `docs/index.html` (what the web link opens) |
| `test/test.py` | Browser tests |
| `tools/screenshots.py` | Retakes the screenshots with made-up tasks |

Edit the files in `src/`, not the built HTML. Building needs only Python 3. The tests and screenshots also need Playwright for Python with Chromium, and the tests need Pillow.

```
python3 build.py
python3 test/test.py
```

For a release, add the version to the top of `VERSIONS` in `src/ui.js`, update the version check in `test/test.py`, then update the badge and changelog here.

## Versioning

Releases are named with their date and a number: `mk1`, `mk2`, `mk3`… The count starts over each day. The version is also shown inside the app. Your data isn't stored in the file, so a new release keeps it, but save a backup first and don't go back to an older version afterwards.

### Changelog

| Version | Notes |
|---|---|
| **2026-12-30 mk2** | **Done for now** logs your time and keeps the rest of the task on your plan. **Finished** marks it complete. Before this, Done always completed the task. |
| **2026-12-30 mk1** | **Log time** for work you already did, planned or not, and it's taken off your plan. **Repeating tasks** come back on their next day after you finish them. |
| **2026-12-29 mk2** | **In person or at home.** Tasks and projects have a place, and so does each day. Suggests a day to go in, can hold travel time, and tells you the day before what you'll be doing on site. |
| **2026-12-29 mk1** | **Change one day of a repeating block.** Move, rename or shorten it for a single day, and the rest stay put. **Put back** returns it to its usual time. |
| **2026-12-28 mk10** | **Pictures on tasks**, by choosing a file, pasting or dropping. Backups include them. Also fixed: several very short tasks in a row could run a few minutes past the break limit. |
| **2026-12-28 mk9** | **Backup reminders** every 2 hours when something has changed since your last backup. Backup files now include the time in their name. |
| **2026-12-28 mk8** | **Important work first.** High-priority tasks and the nearest due dates are scheduled soonest, without making anything else late. The project list puts the nearest due date at the top. |
| **2026-12-28 mk7** | **Time off** for whole days or part of a day. Work due while you're away is planned for before you leave. |
| **2026-12-28 mk6** | **Lunch moves** after or before a meeting that overlaps it. |
| **2026-12-28 mk5** | **Sort** a project's tasks by priority, due date or planned order, including No project. Fixed lowercase day names. |
| **2026-12-28 mk4** | **Numbered steps.** Projects have Step 1, Step 2, Step 3 and so on, with any number of tasks in each. |
| **2026-12-28 mk3** | **Technical** added as a type of work. Version names added. |
| **2026-12-28 mk2** | Ordered first steps in projects. |
| **2026-12-28 mk1** | First release. |

## Credits

The font is [Atkinson Hyperlegible Next](https://github.com/googlefonts/atkinson-hyperlegible-next), built into the file and used under the [SIL Open Font License 1.1](fonts/OFL.txt).

<div align="center"><sub>Daypace · Day Planner · by SeanwithanAI</sub></div>

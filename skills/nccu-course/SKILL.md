---
name: nccu-course
description: Look up courses at NCCU, 國立政治大學 or 政大, live with the nccu-course CLI. Search the whole catalog or one department, check timetable conflicts, read syllabi, and optionally a teacher's ratings. Use when the user asks about 政大 courses, 選課, 排課表, 衝堂, 教學大綱, 開課, or any NCCU course planning.
---

# NCCU course lookup

Every query hits NCCU's public course API live. The CLI prints compact JSON on stdout.

## Setup check, once per session

Run `command -v nccu-course || ls ~/.local/bin/nccu-course`.

- Found on PATH: use `nccu-course`.
- Only in `~/.local/bin`: call it by that full path.
- Missing: install it with `uv tool install git+https://github.com/yyu0310/nccu-course-mcp`. If `uv` is missing too, install uv first with `curl -LsSf https://astral.sh/uv/install.sh | sh`, then run the install again with `~/.local/bin/uv`.

## How to call

`nccu-course <tool> key=value ...`

- List arguments take JSON: `course_ids='["357013001","357041001"]'`
- Before using a tool for the first time in a session, run `nccu-course <tool> --help`. It prints the full parameters, rules and pitfalls for that tool.
- Results can be large: a broad keyword search can return 78 courses. Pipe through `jq` or `python3 -c` and read only the fields you need.
- Exit code 1 means bad input, such as an unknown department or a course id that doesn't exist. The reason is on stderr.

## Tools

| Tool | Use it for |
|---|---|
| `search_all` | School-wide keyword search, filterable by weekday, language, kind, core GE, teacher. Start here when you don't know the department |
| `search_courses` | All courses of one department in one semester |
| `list_departments` | Find a department's code from its name |
| `check_schedule` | Conflict check plus weekly grid for a list of 9-digit course ids. Always run it before presenting a timetable |
| `get_syllabus` | Full syllabus from a course's `syllabus_url` |
| `get_course_rating` | A teacher's evaluation history. Optional, needs the user's own NCCU login |

Semester codes: `1151` is academic year 115, fall term. `1152` is the spring term.

Each course has `name` and `name_en`. Answer in the user's language and use `name_en` for English answers.

## Ratings

`get_course_rating` needs `NCCU_STUDENT_ID` in the environment and the password saved in the OS credential store. The user saves the password themselves. Never ask for the password and never run the command that stores it. When the setup is missing, point the user to the "Optional: course ratings" section of https://github.com/yyu0310/nccu-course-mcp.

## Update

`uv tool upgrade nccu-course-mcp`

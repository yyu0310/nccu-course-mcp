# AGENTS.md: NCCU Course MCP

Context for AI assistants working on this repo.

## What this is

A local stdio MCP server, plus a CLI over the same functions, that queries
NCCU's course-listing API at `es.nccu.edu.tw`, the backend of qrysub.nccu.edu.tw.
It exposes six tools: `search_all`, `check_schedule`, `list_departments`,
`search_courses`, `get_syllabus`, `get_course_rating`. Live-only, with no local
course database.

`get_course_rating` is the one login-required tool. It needs the caller's own
NCCU credentials, the `NCCU_STUDENT_ID` env var plus a macOS Keychain password,
to temporarily add a course to the account's tracking list. That is the only
way to get the teacher's internal rating-page id. Everything else is anonymous,
public data.

Design principle: keep slot parsing, `note_facts` mining and conflict checks in
deterministic code so every model gets the same answer. `credits` is a number,
`list_departments` returns a list, and an empty syllabus returns one explanatory line.
The 22-persona QA run had Haiku pass 5/5 with this setup. Tool docstrings carry the query guide.
They are the only documentation every MCP client is guaranteed to see, and the
CLI prints them for `nccu-course <tool> --help`. NEVER build a docstring by
string concatenation like `"""...""" + X`: it silently becomes `__doc__ = None`
and the tool registers with no description. Test 6g guards this.

## Layout

- `src/nccu_course_mcp/server.py`: FastMCP entry `main()`, the six tools, dept resolution.
- `src/nccu_course_mcp/client.py`: legacy-TLS HTTP session, `search_raw()`, `normalize()`, `fetch_syllabus()`. Each query also hits the English endpoint `/course/en/` to fill `name_en`.
- `src/nccu_course_mcp/cli.py`: `nccu-course` command, `<tool> key=value ...` calls the six tool functions and prints compact JSON. Logs stay off unless `-v`.
- `src/nccu_course_mcp/rate.py`: login, tracking-list add/read/delete, rating-page fetch and parse. Backs `get_course_rating` only, every other tool ignores it.
- `src/nccu_course_mcp/dept_codes.json`: department code↔name snapshot, loaded at import.
- `src/nccu_course_mcp/build_dept_codes.py`: regenerate the snapshot by scanning live.
- `skills/nccu-course/SKILL.md`: Claude Code skill that teaches the agent to use the CLI, the recommended setup for Claude Code users. Keep its tool table in sync with the tools.
- `src/nccu_course_mcp/test_server.py`: functional self-test that hits the live API. The `get_course_rating` section skips itself when `NCCU_STUDENT_ID` is unset.
- `docs/images/make_screenshots.py`: regenerates the README screenshots.

## Run / test

```bash
python -m venv .venv && ./.venv/bin/pip install -e .
./.venv/bin/python src/nccu_course_mcp/test_server.py                             # core tools only
NCCU_STUDENT_ID=<your id> ./.venv/bin/python src/nccu_course_mcp/test_server.py   # plus rating tool
```

## Gotchas: keep these

- **Legacy TLS**: the upstream needs `OP_LEGACY_SERVER_CONNECT`, which Python's
  default SSL rejects. The adapter in `client.py` handles it. Keep it.
- **500-row cap**: broad queries that omit `dp3` are truncated at 500 rows upstream.
  Always query per department with `dp3`.
- **Query shape**: `sem` + `dp3` is enough, `dp1` and `dp2` are optional. For regular
  departments, `dp3` = first 3 digits of a course id = the department code.
- **dp3 codes of school-wide units**: regular departments use the first 3 digits of
  the course id as dp3. School-wide units use their own dp3 codes, fixed on 2026-07-17:
  - 整開 and 通識, such as 107=經濟學 and 2S4=社會科學類通識. Their course ids start with `000`
  - 學分學程: P01 to P79
  - 體育 and 國防: 6S1 and 7S1
  - Alphanumeric college codes such as ZU1, ZC0, NU1, 1T3

  The authoritative code tree is the qrysub frontend static file
  `https://qrysub.nccu.edu.tw/assets/api/unit.json`: 17 L1 units, then the L2 level,
  and L3 is dp3. `build_dept_codes.py` scans that whole tree. The hardcoded NAME dict
  is fallback only.
- **`dept_codes.json` snapshot**: regenerate it each semester with `build_dept_codes.py`.
- **Same name, two codes**: a department name can map to both an undergrad and a
  graduate code, for example 財務管理學系 = 307 and 357. `_resolve_dept` refuses to guess.
- `fetch_syllabus` is host-restricted to `*.nccu.edu.tw`. Keep that check, it is a trust boundary.
- **Keep `mcp<2` pinned in `pyproject.toml`**: mcp 2.x renamed `FastMCP` to `MCPServer` and moved the
  import, so `from mcp.server.fastmcp import FastMCP` fails at startup. A fresh `uvx` install resolves the
  newest mcp and the server dies with "Connection closed". Migrate to the 2.x API before lifting the pin.
- **Call `rate.get_trace_all_data` without a semester segment**: the semester-suffixed
  URL `tracing/{lang}/{sem}/{encstu}/` returns the right record count with every field
  null. That is how the server behaves. The plain `tracing/{lang}/{encstu}/` returns real
  values and already targets the caller's current tracked semester.
- **`teaStatUrl` points at a frameset shell**: it is `statisticAll.jsp-tnum=X`, a page
  with two empty `<frame>`s. The real table lives in the embedded frame
  `statistic.jsp-tnum=X`, the same URL one word shorter. `rate.fetch_rating` does a
  plain string replace before fetching.

## Updating the department snapshot

Run `python src/nccu_course_mcp/build_dept_codes.py 1151` with the target semester.
It rescans live and rewrites `dept_codes.json`.

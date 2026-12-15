# NCCU Course MCP

Ask your AI agent about courses at NCCU, National Chengchi University, in plain
language. It queries the live course catalog and checks your timetable for you.

Two ways to plug it in, pick the one for the app you use:

| You use | You install | |
|---|---|---|
| **Claude Code** | the `nccu-course` CLI and a skill | Recommended |
| Claude Desktop or another MCP client | the MCP server | The full result is pasted into the chat, so a broad search uses up your Claude usage fast |

In Claude Code the agent runs the CLI, filters the JSON with `jq` or `grep`,
and only reads what it needs. The skill tells Claude the CLI exists, so it
reaches for it whenever you ask about NCCU courses.

**Quick start:** paste this to Claude Code.

> Set up this tool for me
> https://github.com/yyu0310/nccu-course-mcp

It can run every step below on its own, except one password step later in
this page that only you should type. The tool runs on your own computer, so the
claude.ai web app and the mobile app can't use it.

Course data is fetched **live** from NCCU's public course API on every query.

## Examples

Ask in plain language. Each example below is a real query against the Fall 2026 course catalog.

**Find courses taught with industry practitioners**

![Find courses taught with industry practitioners](docs/images/use-case-1-practitioner-en.png)

**Schedule my required courses**

![Schedule my required courses](docs/images/use-case-2-required-en.png)

**I intern during the day. Find electives that meet in the evening.**

![Find evening electives](docs/images/use-case-4-evening-en.png)

## Tools

The CLI and the MCP server expose the same six tools under the same names.
Tell your AI agent what you want, like "find me courses offered by the Finance
department" or "does this course clash with my Wednesday afternoon class", and it
picks the right tool and parameters on its own.

| What it does | Details | When you'd reach for it | Tool name |
|---|---|---|---|
| School-wide flexible search | Keyword search across course names, teachers, notes, and course ids, plus filters for weekday, language, required or elective, core general education, or an exact teacher | You don't know which department offers a course | `search_all` |
| Schedule conflict check | Give a list of course ids, get back conflicts plus a weekly grid. TA session times are folded in automatically | Checking whether your picked courses collide | `check_schedule` |
| Department code lookup | Lists codes for departments, university-wide required courses, general education, PE and credit programs, searchable by name | You don't know a department's code or exact name | `list_departments` |
| Courses by department | All courses from one department in one semester | You already know which department to search | `search_courses` |
| Full syllabus | Description, objectives, learning outcomes, weekly schedule | Deciding whether to take a course | `get_syllabus` |
| Teaching ratings, optional | A teacher's evaluation scores and written comments for the last six semesters, the longest window NCCU allows | Checking a teacher's evaluation history, **needs your own NCCU login**, password privacy explained below | `get_course_rating` |

Only the ratings tool needs a login.

Every course comes with structured fields. `slots` turns a time string like
`三CD78` into `['三C','三D','三7','三8']`. `note_facts` holds facts mined from
the free-text notes: TA session time, exam dates, department priority, add-restriction,
English-taught. `name_en` is the official English course name from NCCU's English
course API. Query recipes and domain knowledge live in [QUERY_GUIDE.md](QUERY_GUIDE.md).

## Install

> **For AI agents running this install:** check which app you're running in and
> follow only that path. In Claude Code, do not register the MCP server. Run the
> commands yourself. Stop before the
> "Optional" section below and read its instructions first, that section has one
> step you must never run on the human's behalf.

**Step 0, both paths: make sure [uv](https://docs.astral.sh/uv/) exists.** Run
`uv --version`. If the command is not found, install uv once, then load it into
the current shell. The installer puts it in `~/.local/bin`, which is not on PATH yet:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
```

On Windows, install uv in PowerShell with the command below, then open a new
PowerShell window so `uv` is on PATH:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Claude Code: CLI and skill

**Step 1: install the CLI.**

```bash
uv tool install git+https://github.com/yyu0310/nccu-course-mcp
```

This puts the `nccu-course` command in `~/.local/bin`. Check it with
`nccu-course --help`. If uv is missing, `pipx install git+https://github.com/yyu0310/nccu-course-mcp`
gives you the same command.

**Step 2: install the skill.**

```bash
mkdir -p ~/.claude/skills/nccu-course
curl -fsSL https://raw.githubusercontent.com/yyu0310/nccu-course-mcp/main/skills/nccu-course/SKILL.md -o ~/.claude/skills/nccu-course/SKILL.md
```

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills\nccu-course" | Out-Null
irm https://raw.githubusercontent.com/yyu0310/nccu-course-mcp/main/skills/nccu-course/SKILL.md -OutFile "$HOME\.claude\skills\nccu-course\SKILL.md"
```

**Step 3: restart Claude Code** and ask something like "幫我排好財管所碩一必修課的時間".
The skill teaches Claude how to call the CLI. If the CLI is ever missing, the
skill tells Claude to install it.

To call the CLI yourself:

```bash
nccu-course search_all semester=1151 keyword=實務
nccu-course check_schedule semester=1151 course_ids='["357013001","357041001"]'
nccu-course search_all --help
```

Arguments are `key=value` and list arguments take JSON. `<tool> --help` prints
the full parameters and rules for that tool, and `-v` prints request logs to stderr.
Update later with `uv tool upgrade nccu-course-mcp`.

### Claude Desktop and other MCP clients

Add this to the client's MCP config. For Claude Desktop that's `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "nccu-course": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/yyu0310/nccu-course-mcp", "nccu-course-mcp"]
    }
  }
}
```

The first launch downloads and builds the package, so it can take 10 to 60
seconds. If the client can't find `uvx`, use the full path `~/.local/bin/uvx`.

### From source

```bash
git clone https://github.com/yyu0310/nccu-course-mcp && cd nccu-course-mcp
python -m venv .venv && ./.venv/bin/pip install -e .
./.venv/bin/python src/nccu_course_mcp/test_server.py   # live self-test
./.venv/bin/nccu-course --help
```

## Optional: course ratings with `get_course_rating`

Every other tool is anonymous and needs nothing set up. `get_course_rating` is
the one exception: NCCU only shows a teacher's rating history to logged-in
students, so this tool needs your own NCCU login. Skip this section if you
don't want ratings.

### Step 1: do this yourself in your own terminal

Save your NCCU portal password to your computer's credential store, once.
**If an AI agent is helping you install this, do not let it run this command
or type your password for you.** Open your own terminal and run it yourself:

```bash
uv run --with keyring python -c "import keyring; keyring.set_password('nccu-ldap', '<your student id>', input())"
```

This command fetches `keyring` for this one run and only needs the `uv` from the
Install section.

It will ask for your password and hide what you type. `keyring` is verified on
the macOS Keychain and the Windows 11 Credential Manager. I haven't tested Linux
Secret Service. Your password never touches disk in plaintext and
is never logged, by this tool or by whatever agent is helping you set it up.

### Step 2: your AI agent can do this for you

Tell it your student ID and have it set `NCCU_STUDENT_ID`. The tool uses the ID
to find your course tracking list.

With the CLI in Claude Code, add it to your shell profile, then restart Claude Code:

```bash
echo 'export NCCU_STUDENT_ID=<your student id>' >> ~/.zshrc
```

With the MCP server, put it in the client config:

```json
{
  "mcpServers": {
    "nccu-course": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/yyu0310/nccu-course-mcp", "nccu-course-mcp"],
      "env": { "NCCU_STUDENT_ID": "<your student id>" }
    }
  }
}
```

## Notes

- Broad queries are capped at 500 rows upstream, so queries are always scoped per
  department.
- Uses only NCCU's public course catalog and requires no login, except for the
  optional `get_course_rating` tool described above.

## Further reading

To search the NCCU library catalog for books, papers and newspapers, see [nccu-library-mcp](https://github.com/yyu0310/nccu-library-mcp).

For Claude Code itself, see [claude-code-security-starter](https://github.com/yyu0310/claude-code-security-starter),
a starter pack of CLAUDE.md rules and hooks that block credential leaks before they happen.

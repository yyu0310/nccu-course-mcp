"""nccu-course: call the MCP tools from a shell, print compact JSON.

Usage: nccu-course <tool> key=value ...
  nccu-course search_all semester=1151 keyword=實務
  nccu-course check_schedule semester=1151 course_ids='["357013001","357041001"]'
  nccu-course search_all --help     full parameters and rules for one tool
List arguments take JSON. Add -v to see request logs on stderr.
"""
import inspect
import json
import logging
import sys

from nccu_course_mcp import server as S

TOOLS = {f.__name__: f for f in (S.search_all, S.search_courses, S.check_schedule,
                                 S.list_departments, S.get_syllabus, S.get_course_rating)}


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    verbose = "-v" in argv
    argv = [a for a in argv if a != "-v"]
    logging.getLogger().setLevel(logging.INFO if verbose else logging.WARNING)  # agents read stderr too
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__ + "Tools: " + ", ".join(TOOLS))
        return 0
    tool = TOOLS.get(argv[0])
    if tool is None:
        print(f"unknown tool {argv[0]!r}. Tools: {', '.join(TOOLS)}", file=sys.stderr)
        return 2
    if any(a in ("-h", "--help") for a in argv[1:]):  # same text MCP clients get as the tool description
        print(f"{argv[0]}{inspect.signature(tool)}\n\n{inspect.getdoc(tool)}")
        return 0
    kw = {}
    for a in argv[1:]:
        k, sep, v = a.partition("=")
        if not sep:
            print(f"expected key=value, got {a!r}", file=sys.stderr)
            return 2
        try:
            kw[k] = json.loads(v) if v.startswith("[") else v
        except json.JSONDecodeError as e:
            print(f"{k}: invalid JSON list: {e}", file=sys.stderr)
            return 2
    try:
        out = tool(**kw)
    except (TypeError, ValueError) as e:  # bad/missing params, unknown dept, bad course id
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(out if isinstance(out, str) else json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())

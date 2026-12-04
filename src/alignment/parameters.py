"""Bounded static expansion and matching, not a full Gherkin/Behave runtime."""
import re
import string


def expand_outline(text):
    body, tables, current = [], [], None
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if re.match(r"Examples\s*:", stripped):
            current = {"name": stripped.split(":", 1)[1].strip(), "rows": []}
            tables.append(current)
        elif current is None:
            if stripped.startswith("@"):
                raise ValueError("Tagged Examples are not supported yet")
            body.append(line)
        elif stripped.startswith("|"):
            if not stripped.endswith("|") or "\\" in stripped:
                raise ValueError("Malformed or escaped Examples table is unsupported")
            current["rows"].append((number, [c.strip() for c in stripped[1:-1].split("|")]))
        elif stripped and not stripped.startswith("#"):
            raise ValueError("Unsupported content in Examples block: " + stripped)
    if not tables:
        raise ValueError("Scenario Outline has no Examples table")
    template = "\n".join(body)
    result = []
    for table_index, table in enumerate(tables, 1):
        if len(table["rows"]) < 2:
            raise ValueError("Examples requires headers and at least one data row")
        headers = table["rows"][0][1]
        if any(not h for h in headers) or len(headers) != len(set(headers)):
            raise ValueError("Empty or duplicate Examples header")
        for row_index, (line_number, cells) in enumerate(table["rows"][1:], 1):
            if len(cells) != len(headers):
                raise ValueError("Examples row width differs from headers")
            values = dict(zip(headers, cells))
            def replace(match):
                if match.group(1) not in values:
                    raise ValueError("Examples missing placeholder: " + match.group(1))
                return values[match.group(1)]
            expanded = re.sub(r"<([^<>]+)>", replace, template)
            expanded = re.sub(r"Scenario Outline\s*:", "Scenario:", expanded, count=1)
            result.append({"table": table_index, "row": row_index, "block_line": line_number,
                           "examples_name": table["name"], "values": values, "gherkin": expanded})
    return result


def match_pattern(pattern, text):
    """Support only literal text and untyped named {fields}; reject other formats."""
    try:
        tokens = list(string.Formatter().parse(pattern))
    except ValueError:
        return None
    regex, names, previous_field = [], [], False
    for literal, name, spec, conversion in tokens:
        if name is not None:
            if not re.fullmatch(r"[A-Za-z_]\w*", name) or spec or conversion:
                return None
            if previous_field and not literal:
                return None
        regex.append(re.escape(literal))
        if name is not None:
            if name in names:
                regex.append("(?P=" + name + ")")
            else:
                regex.append("(?P<" + name + ">.+?)")
                names.append(name)
        previous_field = name is not None
    match = re.fullmatch("".join(regex), text)
    return match.groupdict() if match else None

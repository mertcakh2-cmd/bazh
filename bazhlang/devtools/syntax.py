"""Experimental syntax helpers.

These are preprocessing utilities, not parser replacements.
They are intentionally not injected into the interpreter automatically.
"""

def expand(source):
    replacements = {
        "say ": "print ",
    }

    result = []
    for line in source.splitlines():
        stripped = line.lstrip()
        indent = line[:len(line) - len(stripped)]

        for old, new in replacements.items():
            if stripped.startswith(old):
                stripped = new + stripped[len(old):]
                break

        result.append(indent + stripped)

    return "\n".join(result)

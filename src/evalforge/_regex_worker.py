# Copyright YEAR_OF_INITIAL_PUBLICATION Bodepudi Ronith
# SPDX-License-Identifier: Apache-2.0
"""Child process for ``evalforge.regex_guard`` (RR-03). Not a public interface.

Reads one JSON request per line from stdin: ``{"p": pattern, "t": text}``. Writes one JSON answer
per line to stdout: ``{"ok": true, "match": bool}`` or ``{"ok": false, "error": name}``. Exits when
stdin closes. Nothing else is written to stdout.
"""

from __future__ import annotations

import json
import re
import sys
from typing import Final

_CACHE_LIMIT: Final = 32


def _answer(line: str, cache: dict[str, re.Pattern[str]]) -> dict[str, object]:
    try:
        request = json.loads(line)
    except ValueError:
        return {"ok": False, "error": "malformed request"}
    if not isinstance(request, dict):
        return {"ok": False, "error": "malformed request"}
    pattern = request.get("p")
    text = request.get("t")
    if not isinstance(pattern, str) or not isinstance(text, str):
        return {"ok": False, "error": "malformed request"}
    compiled = cache.get(pattern)
    if compiled is None:
        try:
            compiled = re.compile(pattern)
        except re.error:
            return {"ok": False, "error": "invalid regular expression"}
        if len(cache) >= _CACHE_LIMIT:
            cache.clear()
        cache[pattern] = compiled
    return {"ok": True, "match": compiled.search(text) is not None}


def main() -> int:
    cache: dict[str, re.Pattern[str]] = {}
    for line in sys.stdin:
        answer = _answer(line, cache)
        sys.stdout.write(json.dumps(answer) + "\n")
        sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

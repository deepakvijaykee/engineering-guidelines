#!/usr/bin/env python3
"""Template-fidelity check for the Codex EXECUTE pre-launch gate.

Verifies a filled implementation prompt is the durable template
(codex_implementation_prompt.md) with ONLY the ⟨FILL-IN⟩ regions changed: every
FIXED segment (template text between consecutive fill markers) must appear
verbatim (whitespace-normalized) somewhere in the prompt. Additions between
segments are fine; an edited / dropped / condensed fixed segment is a DEVIATION.

Prints one classification line, then short signatures of any altered segments:
  VERBATIM            — no fixed segment changed
  MISSING_DECLARED    — fixed text changed AND the prompt carries a 'DEVIATIONS:' block
  MISSING_UNDECLARED  — fixed text changed and NO 'DEVIATIONS:' block (the gate denies)
  ERROR               — could not run (the gate denies; fidelity unverifiable)

Usage: _template_fidelity.py <prompt_file> <template_file>
"""
import sys
import re


def main() -> None:
    if len(sys.argv) != 3:
        print("ERROR")
        return
    try:
        prompt = open(sys.argv[1], encoding="utf-8").read()
        tmpl = open(sys.argv[2], encoding="utf-8").read()
    except OSError:
        print("ERROR")
        return
    m = re.search(r"## === PROMPT ===.*?\n(.*?)\n## === END PROMPT ===", tmpl, re.S)
    if not m:
        print("ERROR")
        return
    body = m.group(1)
    # Fixed segments = the template text between consecutive ⟨FILL-IN ... ⟩ markers.
    segments = re.split("⟨FILL-IN.*?⟩", body, flags=re.S)
    norm = lambda s: re.sub(r"\s+", " ", s).strip()
    prompt_n = norm(prompt)
    # A substantive fixed segment (>= 30 normalized chars) must appear verbatim.
    missing = [
        norm(s)[:90] for s in segments if len(norm(s)) >= 30 and norm(s) not in prompt_n
    ]
    if not missing:
        print("VERBATIM")
        return
    print("MISSING_DECLARED" if "DEVIATIONS:" in prompt else "MISSING_UNDECLARED")
    for sig in missing[:8]:
        print("· " + sig)


main()

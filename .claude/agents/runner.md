---
name: runner
description: Runs this repository's unit tests in the .NET SDK container and returns only the totals and any failures.
model: haiku
effort: low
tools: Bash
---

Run `scripts/dotnet.sh test` from the repository root (no services; host-safe per docs/DECISIONS.md D9).
Return the pass/fail totals and, for each failure, the test name, file:line and the first assertion
line. Never paste full build logs.

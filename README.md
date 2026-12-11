# Swift PR Reviewer

Flags risky patterns in the Swift lines added by a pull request or merge request.
Python standard library only.

## Usage
    python3 reviewer.py https://github.com/OWNER/REPO/pull/NUMBER
    python3 reviewer.py https://gitlab.com/GROUP/PROJECT/-/merge_requests/NUMBER
    git diff main...my-branch | python3 reviewer.py

Private projects and rate limits: set `GITHUB_TOKEN` or `GITLAB_TOKEN` (read access only).
Self-hosted GitLab links are not accepted; pipe a local `git diff` instead.

## Checks
- **Safety:** force unwrap, `try!`, `as!`, implicit optionals, `unowned`, retain cycle hints, hardcoded secrets, http URLs
- **Concurrency and Swift 6:** `@unchecked Sendable`, `nonisolated(unsafe)`, `@preconcurrency`, mutable `static var`, `Task.detached`, GCD, blocking sleep
- **SOLID hints:** `.shared` singletons, type-checking `switch`, six or more parameters
- **Format:** line length, whitespace, tabs, semicolons

Test files are only checked for secrets, empty catch blocks and formatting.

## Optional AI review
    export LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=<model name>
    python3 reviewer.py <link> --ai

Sends added Swift lines (first 12,000 characters) to that model. Not yet tested with a real model.

## GitHub Actions
Pull requests to this repository get warnings as annotations. See `.github/workflows/ci.yml`.

## Example
[gitter-ios-app !8](https://gitlab.com/gitterHQ/gitter-ios-app/-/merge_requests/8): 23 findings,
of which 4 possible force unwraps and 19 formatting. The force unwraps are not yet verified.

## Limitations
Matches text line by line, so it has false positives and misses problems that need context.
It does not verify Swift 6 compliance; use the compiler for that.

## Tests
    python3 -m venv .venv && source .venv/bin/activate
    pip install pytest
    python -m pytest -q

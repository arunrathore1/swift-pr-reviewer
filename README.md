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

## Review with an AI model (optional)
`--ai` adds a model-based SOLID design review to the rule checks. Any OpenAI-compatible API works.

### Local model with Ollama (macOS, code stays on your machine)
    brew install ollama
    brew services start ollama
    ollama pull qwen2.5-coder:7b      # several GB download

    export LLM_BASE_URL=http://localhost:11434/v1
    export LLM_MODEL=qwen2.5-coder:7b
    python3 reviewer.py https://github.com/OWNER/REPO/pull/NUMBER --ai

### Hosted model
    export LLM_BASE_URL=<provider API base URL>
    export LLM_MODEL=<model name>
    export LLM_API_KEY=<your key>
    python3 reviewer.py <link> --ai

Never commit your key. A hosted model receives the added Swift lines, so get approval before using it on private code.

### Reading the output
- Findings from the model are labelled `ai-SRP`, `ai-OCP`, `ai-LSP`, `ai-ISP` or `ai-DIP`.
- `AI review skipped` means the model could not be reached or returned an unusable reply. Rule findings still print.
- Check AI findings yourself; they can be wrong.
- Only the first 12,000 characters of added code are reviewed, and test files are excluded.
- The AI step has not yet been tested with a real model.

### Remove the local model
    ollama rm qwen2.5-coder:7b
    brew services stop ollama
    brew uninstall ollama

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

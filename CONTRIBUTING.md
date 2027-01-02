# Contributing

Thanks for considering a contribution.

## Before you start

1. Search existing issues and pull requests to avoid duplicate work.
2. For a substantial change, open an issue first and describe the problem and proposed solution.
3. Keep changes focused. Do not combine unrelated refactors with feature work.
4. Do not include API keys, bearer tokens, passwords, personal data, or generated private files.

## Pull requests

A useful pull request should include:

- What changed and why.
- The exact files or component affected.
- Steps to reproduce or verify the change.
- Relevant screenshots or logs when they help explain a user-facing change.
- Any compatibility or security considerations.

## Local checks

For Blender MCP changes:

```bash
python -m pip install -r blender-remote-mcp/requirements.txt
python -m compileall -q blender-remote-mcp
python -m pip check
```

If Blender is available, also test the affected tool in a disposable environment. Do not claim Blender integration passed when only Python syntax checks were run.

For Markdown-only changes, keep headings, links, code fences, and tables valid. The GitHub Actions workflow runs Markdown lint.

## Review expectations

Maintainers review contributions for correctness, clarity, scope, security, and compatibility. Passing CI is necessary but does not automatically mean a change will be merged.

## Contributor recognition

Contributors are credited for their actual accepted work. Please do not submit trivial or artificial changes solely to increase contributor counts or repository metrics.

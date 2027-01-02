# My ChatGPT Skill

[![Quality checks](https://github.com/bkpandey10771-create/My-chatgpt-skill/actions/workflows/quality.yml/badge.svg?branch=oss-readiness-quality-baseline)](https://github.com/bkpandey10771-create/My-chatgpt-skill/actions/workflows/quality.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An open-source collection of practical AI prompts and workflow experiments, including a small authenticated Blender Remote MCP server and a Poly Haven asset workflow guide.

The repository is evolving. Some components are documentation or prompt guides; they are not standalone hosted services.

## What's included

| Path | Purpose | Status |
| --- | --- | --- |
| `blender-remote-mcp/` | Authenticated MCP server with fixed Blender scene tools | Experimental; test in a disposable environment first |
| `skills/polyhaven-assets/` | Instructions for finding and using Poly Haven assets | Guide; requires tools/API access in the host environment |
| `docs/BLENDER-CODESPACE-SETUP.md` | Blender Codespaces setup and recovery notes | Environment-specific notes |
| `docs/BLENDER-MCP-BETA-TESTING.md` | Reproducible smoke-test steps and bug-report checklist | Beta testing guide |
| `scripts/install-blender-5.3.0.sh` | Installs the pinned Blender archive in a Linux environment | Linux x86_64 only |
| `skill-*.md` | Beginner prompt resources for business, coding, content, English, health, motivation, photos, resumes, stories, study, and YouTube | Prompt resources; see the [English skill](skill-english.md) as one example |
| `claude-3d-animated-shorts-main.zip` | Source archive retained for the animation workflow | Review its upstream license before redistribution |

## Blender Remote MCP

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the request flow, security boundaries, and validation levels.

The server exposes a limited set of tools that run Blender in background mode:

- `blender_status`
- `create_starter_scene`
- `build_blender_scene`
- `render_saved_scene`
- `list_blender_outputs`

It does not intentionally expose arbitrary shell or Python execution. It is experimental and is not a production service.

### Requirements

- Linux x86_64 environment such as GitHub Codespaces
- Python 3.10+
- Blender 5.3.0 at the default path, or set `BLENDER_BIN`
- A private bearer token file at `~/.config/blender-mcp/token`

### Install

From the repository root:

```bash
python3 -m venv .venv-mcp
source .venv-mcp/bin/activate
python -m pip install --upgrade pip
python -m pip install -r blender-remote-mcp/requirements.txt
mkdir -p "$HOME/.config/blender-mcp"
python3 -c 'import secrets,pathlib; p=pathlib.Path.home()/".config/blender-mcp/token"; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(secrets.token_urlsafe(32)); p.chmod(0o600); print("Token created:",p)'
```

Set the Blender executable if it is not at the default path:

```bash
export BLENDER_BIN="$HOME/apps/blender-5.3.0-linux-x64/blender"
python blender-remote-mcp/server.py
```

The server listens on port 8000 and binds to `127.0.0.1` by default. This keeps it reachable only from the same host. If a private development environment requires an externally forwarded listener, explicitly set `BLENDER_MCP_HOST=0.0.0.0` and keep the forwarded port private; do not expose it to the public internet. The `/health` endpoint is intentionally unauthenticated and reports only service status. The MCP endpoint requires a bearer token.

**Security:** Never commit the token, paste it into public issues, or expose the MCP port without authentication. Use a private Codespaces port while testing. Before connecting any cloud client, verify the authentication and HTTPS setup independently. Stop the server when it is not needed.

## Poly Haven asset guide

See [skills/polyhaven-assets/SKILL.md](skills/polyhaven-assets/SKILL.md). It describes a live-catalog workflow and does not bundle the Poly Haven catalog or grant network/filesystem permissions by itself.

## Development checks

Install the MCP dependencies and run:

```bash
python -m pip install -r blender-remote-mcp/requirements.txt
python -m compileall -q blender-remote-mcp
python -m pip check
python -m unittest discover -s tests -v
```

The GitHub Actions workflow additionally installs Blender 5.3.0 and runs two background integration tests that create scenes, save `.blend` files, and render PNG outputs. It also runs Markdown lint. The latest recorded CI run passed these checks; see the [quality workflow](https://github.com/bkpandey10771-create/My-chatgpt-skill/actions/workflows/quality.yml) for current results.

For manual end-to-end validation of the MCP server tools and authentication flow, follow the [beta testing guide](docs/BLENDER-MCP-BETA-TESTING.md) in a private disposable environment. CI integration tests exercise Blender scene creation and rendering through the Python server functions; they are not a substitute for independent client-to-server MCP testing.

## Skill authoring resources

- Use the [reusable skill template](docs/SKILL-TEMPLATE.md) when adding a prompt.
- Review the [prompt quality checklist](docs/PROMPT-QUALITY-CHECKLIST.md) before publishing.
- See [example usage](examples/README.md) for illustrative input and output structures.

## Feedback and testing

Honest feedback is welcome, including reports that something was confusing or did not work. You do not need to be an expert.

- [Share general feedback](https://github.com/bkpandey10771-create/My-chatgpt-skill/issues/7) about usefulness, missing features, and documentation.
- [Try the Blender Remote MCP beta](https://github.com/bkpandey10771-create/My-chatgpt-skill/issues/4) and report your OS, Blender version, exact tools tested, and results.
- [Review the end-to-end MCP client test](https://github.com/bkpandey10771-create/My-chatgpt-skill/issues/5) and point out missing cases.
- [Suggest a feature](https://github.com/bkpandey10771-create/My-chatgpt-skill/issues/new?template=feature_request.yml) or [propose a new skill](https://github.com/bkpandey10771-create/My-chatgpt-skill/issues/new?template=skill_proposal.md).

Please report only what you actually tried. Never share passwords, API keys, bearer tokens, private URLs, or personal data. Stars are optional; useful, specific feedback matters more.

## Contributing

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening an issue or pull request. Small, reproducible changes with clear validation are preferred. Use the [pull request template](.github/PULL_REQUEST_TEMPLATE.md) and the GitHub issue forms for [bug reports](.github/ISSUE_TEMPLATE/bug_report.yml), [feature requests](.github/ISSUE_TEMPLATE/feature_request.yml), or [skill proposals](.github/ISSUE_TEMPLATE/skill_proposal.md).

## Security

For security-sensitive reports, follow [SECURITY.md](SECURITY.md). Do not publish secrets or live endpoint credentials in an issue.

## License and third-party materials

See [docs/LICENSING-STATUS.md](docs/LICENSING-STATUS.md) for the scope of the repository license and the separate terms that apply to third-party materials.

Check the repository license and any file-specific notices before reusing or redistributing material. Third-party archives, assets, trademarks, and upstream materials may have separate terms. Poly Haven assets remain subject to Poly Haven's terms and attribution requirements.

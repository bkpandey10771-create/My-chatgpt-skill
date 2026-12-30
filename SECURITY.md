# Security Policy

## Supported status

This repository is an experimental open-source project. The Blender Remote MCP server is not advertised as a production-hardened service.

## Reporting a vulnerability

Please do not publish credentials, bearer tokens, private endpoint URLs, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature for this repository when available. If it is unavailable, contact the repository maintainer privately through GitHub.

Include:

- A concise description of the issue.
- Affected file or component.
- Reproduction steps that do not expose real credentials or other users' data.
- Potential impact and any suggested mitigation.

## Deployment precautions

- Keep the bearer token outside the repository and restrict its file permissions.
- Never expose the MCP endpoint without authentication.
- Use HTTPS for remote connections.
- Do not share live credentials in chat, screenshots, issues, or logs.
- Run the server in an isolated environment and stop it when not in use.
- Treat the unauthenticated `/health` endpoint as a minimal liveness check only; do not add secrets or sensitive diagnostics to it.

## Response

The maintainer will acknowledge reports when practical, investigate, and coordinate a fix or mitigation before public disclosure where possible.

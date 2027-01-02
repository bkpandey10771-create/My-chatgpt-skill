# Project architecture and support boundaries

## Repository scope

This repository is a collection of practical AI workflow resources. Its most substantial executable component is the experimental Blender Remote MCP server.

## Blender Remote MCP request path

1. An MCP-compatible client sends a Streamable HTTP request.
2. Starlette middleware checks the bearer token stored outside the repository.
3. FastMCP dispatches one of the explicitly registered tools.
4. Tool functions validate their inputs before building a fixed JSON task description.
5. The server starts the configured Blender executable in background mode with the checked-in task script and a temporary task configuration.
6. Blender writes the project scene and render outputs to the configured output directory, ignored by Git.

## Security boundaries

- The MCP server does not expose a general-purpose shell or arbitrary Python tool.
- User-provided scene descriptions are restricted to a small set of primitive object types and bounded numeric/text fields.
- The bearer token is read from a private file; it must never be committed or shared.
- The service is experimental. Authentication alone does not make public internet exposure safe.
- Use a private, disposable environment and independently configure HTTPS before any remote client connection.
- Treat Blender and its dependencies as trusted local executables; do not run this service with untrusted filesystem access or elevated privileges.

## Validation levels

- Unit tests cover input validation, authentication comparison, and temporary task-file cleanup without launching Blender.
- CI checks Python syntax, dependency consistency, unit tests, and Markdown formatting.
- The dedicated CI integration step installs Blender 5.3.0 and runs two Blender-backed tests through the server's Python tool functions: starter-scene creation followed by saved-scene rendering, and custom-scene creation with rendering. Both verify that a non-empty PNG and the saved `.blend` file are produced.
- CI also runs a separate MCP client integration test against a real local Streamable HTTP server. It checks that unauthenticated access is rejected, an authenticated MCP client can initialize and discover tools, and the client can call Blender tools and verify generated files.
- These automated tests do not replace independent testing by an external user, nor do they validate remote deployment, HTTPS termination, or public-network configuration. Keep the service private.
- Report exactly which validation level was performed; do not describe a unit-only pass as a successful Blender integration test.

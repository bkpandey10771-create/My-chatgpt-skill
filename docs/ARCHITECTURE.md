# Project architecture and support boundaries

## Repository scope

This repository is a collection of practical AI workflow resources. Its most substantial executable component is the experimental Blender Remote MCP server.

## Blender Remote MCP request path

1. An MCP-compatible client sends a Streamable HTTP request.
2. Starlette middleware checks the bearer token stored outside the repository.
3. FastMCP dispatches one of the explicitly registered tools.
4. Tool functions validate their inputs before building a fixed JSON task description.
5. The server starts the configured Blender executable in background mode with the checked-in task script.
6. Blender writes the project scene and render outputs to the repository's ignored `output/` directory.

## Security boundaries

- The MCP server does not expose a general-purpose shell or arbitrary Python tool.
- User-provided scene descriptions are restricted to a small set of primitive object types and bounded numeric/text fields.
- The bearer token is read from a private file; it must never be committed or shared.
- The service is experimental. Authentication alone does not make public internet exposure safe.
- Use a private, disposable environment and independently configure HTTPS before any remote client connection.

## Validation levels

- Unit tests cover input validation and temporary task-file cleanup without launching Blender.
- CI checks Python syntax, dependency consistency, unit tests, and Markdown formatting.
- A real Blender integration test must separately verify scene creation, save, render, and output listing on a machine with the supported Blender binary installed.
- Do not describe a unit/CI pass as proof that a Blender render integration test passed.

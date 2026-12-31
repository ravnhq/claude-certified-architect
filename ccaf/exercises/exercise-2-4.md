# Exercise 2.4 — Configure MCP Servers with Scoping and Environment Variables

**Beginner · 30 minutes**

[MCP](https://code.claude.com/docs/en/mcp)

1. Configure a reviewed local mock catalog server in project-root .mcp.json. Review the configuration before approving it.
   *Why:* A project file shares the command with the team.
   **Check:** A stdio entry gives the executable and arguments. The example assumes a mock server script in the project.
2. Set a mock catalog name using ${LAB_CATALOG} in the server’s env map.
   *Why:* Variable expansion allows machine-specific configuration.
   **Check:** Only the variable reference appears in the file. The mock server sees your local value when started.
3. Compare --scope user and --scope local in a disposable Claude Code profile.
   *Why:* User scope applies across projects. Local scope applies privately to one project. Both use ~/.claude.json.
   **Check:** List servers in two projects and record which entries are visible in each.
4. Expose a catalog as an MCP resource with a URI and media type.
   *Why:* A client can discover and read a resource as context.
   **Check:** List the resource and read its contents. Confirm the selected client supports resources.
5. Describe when to use the catalog lookup and when to search the repository.
   *Why:* Different tools see different data.
   **Check:** A catalog question and a local code question route to appropriate tools.

[Original topic](https://claudecertificationguide.com/learn/2-tool-design-mcp/2-4-mcp-server-integration#build-exercise) · [All exercises](README.md)

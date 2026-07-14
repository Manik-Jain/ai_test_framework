# RBC Test Framework

This scaffold provides a small workflow for turning a story ticket into generated Markdown and Playwright files.

## Usage

```bash
python -m rbc_test_framework.cli ABC-123
```

The CLI accepts a ticket identifier, resolves story details through an MCP-style provider, fetches Confluence context when links are present, and writes output into a per-story directory.

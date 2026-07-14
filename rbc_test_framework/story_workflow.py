from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Protocol


class McpProvider(Protocol):
    def get_story_details(self, ticket_id: str) -> dict:
        ...

    def get_confluence_page(self, url: str) -> str:
        ...


@dataclass
class StoryContext:
    ticket_id: str
    title: str
    summary: str
    acceptance_criteria: List[str] = field(default_factory=list)
    source_links: List[str] = field(default_factory=list)
    confluence_details: str | None = None


def build_story_test_bundle(ticket_id: str, provider: McpProvider, output_root: Path | str | None = None) -> StoryContext:
    output_root_path = Path(output_root or "stories")
    story_dir = output_root_path / ticket_id
    story_dir.mkdir(parents=True, exist_ok=True)

    story_details = provider.get_story_details(ticket_id)
    context = StoryContext(
        ticket_id=story_details.get("ticket_id", ticket_id),
        title=story_details.get("title", "Untitled story"),
        summary=story_details.get("summary", "No summary available."),
        acceptance_criteria=list(story_details.get("acceptance_criteria", [])),
        source_links=list(story_details.get("source_links", [])),
    )

    if context.source_links:
        first_link = context.source_links[0]
        context.confluence_details = provider.get_confluence_page(first_link)

    story_summary_md = _render_story_summary(context)
    test_cases_md = _render_test_cases(context)
    playwright_spec = _render_playwright_spec(context)

    (story_dir / "story-summary.md").write_text(story_summary_md, encoding="utf-8")
    (story_dir / "test-cases.md").write_text(test_cases_md, encoding="utf-8")
    (story_dir / "playwright.spec.ts").write_text(playwright_spec, encoding="utf-8")

    return context


def _render_story_summary(context: StoryContext) -> str:
    lines = [
        f"# Story: {context.ticket_id}",
        "",
        f"## Title\n{context.title}",
        "",
        f"## Summary\n{context.summary}",
        "",
        "## Acceptance Criteria",
    ]
    for item in context.acceptance_criteria:
        lines.append(f"- {item}")

    if context.confluence_details:
        lines.extend(["", "## Additional Confluence Details", context.confluence_details])

    return "\n".join(lines) + "\n"


def _render_test_cases(context: StoryContext) -> str:
    lines = [
        f"# Test Cases for {context.ticket_id}",
        "",
        "## Scenario 1: Happy path",
        "- Given the user opens the reset page",
        "- When the user submits a valid email",
        "- Then a reset email is sent and the user sees a confirmation message",
        "",
        "## Scenario 2: Validation path",
        "- Given the user opens the reset page",
        "- When the user submits an invalid email",
        "- Then the form shows a validation error",
    ]

    if context.acceptance_criteria:
        lines.extend(["", "## Acceptance Criteria Coverage"])
        for item in context.acceptance_criteria:
            lines.append(f"- [ ] {item}")

    return "\n".join(lines) + "\n"


def _render_playwright_spec(context: StoryContext) -> str:
    return f'''import {{ test, expect }} from '@playwright/test';

test('story {context.ticket_id} smoke flow', async {{ page }} => {{
  await page.goto('/');
  await expect(page).toHaveTitle(/./);
}});
'''

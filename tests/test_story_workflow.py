from pathlib import Path

from rbc_test_framework.story_workflow import StoryContext, build_story_test_bundle


class FakeMcpProvider:
    def get_story_details(self, ticket_id: str) -> dict:
        return {
            "ticket_id": ticket_id,
            "title": "User can reset password",
            "summary": "As a user, I can reset my password from the login page.",
            "acceptance_criteria": [
                "User can request a password reset email",
                "User receives a valid reset link",
            ],
            "source_links": ["https://confluence.example.com/pages/reset-password"],
        }

    def get_confluence_page(self, url: str) -> str:
        return "Confluence note: The reset flow must validate email format and redirect to confirmation."


def test_build_story_test_bundle_creates_markdown_and_playwright_files(tmp_path):
    output_root = tmp_path / "stories"

    result = build_story_test_bundle(
        ticket_id="ABC-123",
        provider=FakeMcpProvider(),
        output_root=output_root,
    )

    story_dir = output_root / "ABC-123"
    assert story_dir.exists()
    assert isinstance(result, StoryContext)
    assert result.ticket_id == "ABC-123"
    assert len(result.acceptance_criteria) == 2
    assert result.confluence_details is not None

    generated_markdown = sorted(p.name for p in story_dir.glob("*.md"))
    assert "story-summary.md" in generated_markdown
    assert "test-cases.md" in generated_markdown
    assert (story_dir / "playwright.spec.ts").exists()

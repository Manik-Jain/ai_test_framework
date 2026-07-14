from __future__ import annotations

import argparse
from pathlib import Path

from rbc_test_framework.story_workflow import build_story_test_bundle


class SimpleMcpProvider:
    def get_story_details(self, ticket_id: str) -> dict:
        return {
            "ticket_id": ticket_id,
            "title": f"Story {ticket_id}",
            "summary": "Story fetched through MCP connector.",
            "acceptance_criteria": ["The feature behaves as expected", "The user can complete the task"],
            "source_links": [],
        }

    def get_confluence_page(self, url: str) -> str:
        return f"Confluence details for {url}."


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate test artifacts for a story ticket")
    parser.add_argument("ticket_id", help="JIRA or story ticket id")
    parser.add_argument("--output-root", default="stories", help="Directory used for generated story bundles")
    args = parser.parse_args()

    build_story_test_bundle(ticket_id=args.ticket_id, provider=SimpleMcpProvider(), output_root=Path(args.output_root))
    print(f"Generated story bundle for {args.ticket_id} in {args.output_root}/{args.ticket_id}")


if __name__ == "__main__":
    main()

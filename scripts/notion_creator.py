# /// script
# dependencies = [
#   "notion-client",
#   "python-dotenv",
# ]
# ///

import os
import argparse
import re
from typing import List, Dict, Any
from notion_client import Client
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(dotenv_path=Path.cwd() / ".env")

# --- Markdown to Notion Block Conversion Utilities --

def parse_rich_text(text: str) -> List[Dict[str, Any]]:
    """
    Splits text into rich text fragments with bold (**bold**), italic (*italic*), and inline code (`code`) support.
    """
    # Regex to find **bold**, *italic*, `code`, or plain text
    parts = re.split(r'(\*\*.*?\*\*|\*[^*]+\*|`[^`]+`)', text)
    rich_text = []

    for part in parts:
        if not part:
            continue

        annotations = {}
        content = part

        if part.startswith('**') and part.endswith('**'):
            annotations['bold'] = True
            content = part[2:-2]
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            annotations['italic'] = True
            content = part[1:-1]
        elif part.startswith('`') and part.endswith('`') and len(part) > 2:
            annotations['code'] = True
            content = part[1:-1]
        if content:
            rich_text.append({
                "type": "text",
                "text": {"content": content},
                "annotations": annotations
            })
    if not rich_text:
        rich_text = [{"type": "text", "text": {"content": text}}]
    return rich_text


def markdown_to_blocks(markdown_text: str) -> List[Dict[str, Any]]:
    """
    Improved markdown to Notion block converter.
    Supports: headings, lists, paragraphs, code blocks, images, dividers, and bold/italic text.
    """
    blocks = []
    lines = markdown_text.split('\n')
    in_code_block = False
    code_content = []
    code_language = "plain text"

    for line in lines:
        stripped_line = line.strip()
        # Divider (Horizontal Line)
        if stripped_line == '---':
            blocks.append({
                "object": "block",
                "type": "divider",
                "divider": {}
            })
            continue

        # Code block toggle
        if line.startswith('```'):
            if in_code_block:
                # Close code block
                code_text = "\n".join(code_content)
                blocks.append({
                    "object": "block",
                    "type": "code",
                    "code": {
                        "rich_text": [{"type": "text", "text": {"content": code_text}}],
                        "language": code_language
                    }
                })
                code_content = []
                in_code_block = False
            else:
                # Open code block
                in_code_block = True
                code_language = line[3:].strip() or "plain text"
            continue

        if in_code_block:
            code_content.append(line)
            continue
        # Heading 1
        if line.startswith('# '):
            blocks.append({
                "object": "block",
                "type": "heading_1",
                "heading_1": {"rich_text": parse_rich_text(line[2:])}
            })
        # Heading 2
        elif line.startswith('## '):
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {"rich_text": parse_rich_text(line[3:])}
            })
        # Heading 3
        elif line.startswith('### '):
            blocks.append({
                "object": "block",
                "type": "heading_3",
                "heading_3": {"rich_text": parse_rich_text(line[4:])}
            })
        # Numbered list (e.g., "1. ", "2. ", etc.)
        elif re.match(r'^\d+\.\s', line):
            match = re.match(r'^\d+\.\s(.*)$', line)
            if match:
                blocks.append({
                    "object": "block",
                    "type": "numbered_list_item",
                    "numbered_list_item": {"rich_text": parse_rich_text(match.group(1))}
                })
        # Bullet list
        elif line.startswith('- ') or line.startswith('* '):
            blocks.append({
                "object": "block",
                "type": "bulleted_list_item",
                "bulleted_list_item": {"rich_text": parse_rich_text(line[2:])}
            })
        # Image block: ![alt](url)
        elif line.startswith('![') and '](' in line and line.endswith(')'):
            match = re.search(r'!\[(.*?)\]\((.*?)\)', line)
            if match:
                image_url = match.group(2)
                blocks.append({
                    "object": "block",
                    "type": "image",
                    "image": {
                        "type": "external",
                        "external": {"url": image_url}
                    }
                })
        # Blockquote (using callout as Notion doesn't have a simple blockquote in the same way)
        elif line.startswith('> '):
            content = line[2:].strip()
            icon = "💡"
            if content.startswith('[!NOTE]'):
                icon = "ℹ️"
                content = content[7:].strip()
            elif content.startswith('[!IMPORTANT]'):
                icon = "⚠️"
                content = content[12:].strip()
            elif content.startswith('[!TIP]'):
                icon = "🌟"
                content = content[6:].strip()
            blocks.append({
                "object": "block",
                "type": "callout",
                "callout": {
                    "rich_text": parse_rich_text(content),
                    "icon": {"emoji": icon}
                }
            })
        # Paragraph
        elif stripped_line:
            blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {"rich_text": parse_rich_text(line)}
            })
    return blocks

# --- Main Script ---

def create_notion_page(title: str, content: str):
    notion_token = os.getenv("NOTION_TOKEN")
    parent_page_id = os.getenv("PAGE_ID")
    if not notion_token:
        print("Error: NOTION_TOKEN not found in .env")
        return
    if not parent_page_id:
        print("Error: PAGE_ID not found in .env")
        return

    # Sanitize Page ID: Notion IDs are 32 chars long (sometimes with hyphens).
    sanitized_id = parent_page_id.split('-')[-1] if '-' in parent_page_id else parent_page_id
    if len(sanitized_id) > 32:
        sanitized_id = sanitized_id[-32:]
    try:
        notion = Client(auth=notion_token)
        blocks = markdown_to_blocks(content)
        print(f"Converting {len(blocks)} blocks...")

        # Notion limits to 100 blocks per request
        BATCH_SIZE = 100
        first_batch = blocks[:BATCH_SIZE]
        remaining_blocks = blocks[BATCH_SIZE:]

        new_page = notion.pages.create(
            parent={"page_id": sanitized_id},
            properties={
                "title": [{"text": {"content": title}}]
            },
            children=first_batch
        )
        page_id = new_page["id"]
        print(f"Page created: {new_page['url']} ({len(first_batch)} blocks)")

        # Append remaining blocks in batches
        offset = BATCH_SIZE
        for i in range(0, len(remaining_blocks), BATCH_SIZE):
            batch = remaining_blocks[i:i + BATCH_SIZE]
            notion.blocks.children.append(block_id=page_id, children=batch)
            offset += len(batch)
            print(f"  Appended: {offset}/{len(blocks)} blocks")
        print(f"Success! All {len(blocks)} blocks added.")
    except Exception as e:
        print(f"Failed to create page: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a Notion page from Markdown.")
    parser.add_argument("--title", required=True, help="Title of the Notion page.")
    parser.add_argument("--content", help="Markdown content of the page.")
    parser.add_argument("--file", "-f", help="Path to a markdown file to read content from.")
    args = parser.parse_args()

    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            content = f.read()
    elif args.content:
        content = args.content
    else:
        parser.error("Either --content or --file must be provided")

    create_notion_page(args.title, content)

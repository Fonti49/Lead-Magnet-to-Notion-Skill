---
name: notion-lead-magnet
description: |
  Transforms sources (docs, links, files, text explanations) into a structured Notion page published via API.
  Use when the user says "create a lead magnet", "create a value gift", "publish to notion", "new notion lead magnet", "generate a notion guide".
argument-hint: [topic]
allowed-tools: Bash(uv run *), Bash(cp *), Read, Write, Edit
---

# Notion Lead Magnet

Transforms disparate sources into a structured, engaging Notion page ready to share as a Lead Magnet / Value Gift.

## Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `NOTION_TOKEN` | `env:NOTION_TOKEN` | Notion API token (ntn_xxx) |
| `PAGE_ID` | `env:PAGE_ID` | Parent Notion page ID |
| `LANGUAGE` | `fr` | Writing language (en, fr) |
| `ARCHIVE_DIR` | `lead_magnets` | Archive folder for Markdown files |

Every reference in the skill to these parameters MUST point back to this section.
This is the SINGLE SOURCE OF TRUTH — never duplicate these values elsewhere.

## Prerequisites

1. `.env` at project root containing `NOTION_TOKEN` and `PAGE_ID`
2. `uv` installed (Python package manager)
3. Python dependencies: `notion-client`, `python-dotenv`

## Instructions

### Step 1: Collect inputs

**MANDATORY: Use the `AskUserQuestion` tool** to collect all inputs at once. Load its schema first via `ToolSearch("select:AskUserQuestion")` if not already available.

Ask these questions simultaneously in a single `AskUserQuestion` call — do NOT print them as plain text:

- **Topic**: What is the Lead Magnet topic? (options: "I'll describe the topic" / "I have sources to provide")
- **Target**: Who is the target (client avatar)? (options: "I'll specify" / "To determine — topic is enough")
- **CTA**: What final call-to-action? (options: "Booking call" / "Newsletter signup" / "Service discovery" / "Custom")

**Follow-up questions (after the first block):**
- Detailed topic if not yet provided
- Source material (links, files, snippets)

**Skip Step 1 if** the user already provided topic, target, and CTA in their initial message. Proceed directly to Step 2.

### Step 2: Prepare the workspace

**IMPORTANT — file location**: All paths (`.tmp/`, `ARCHIVE_DIR`) are relative to the **current working directory** (the user's project), NOT the skill directory. Never use the skill directory as a base for output files.

Run the preparation script:

```bash
uv run ${CLAUDE_SKILL_DIR}/scripts/lead_magnet_generator.py
```

The script creates files in the **current working directory**:
- `.tmp/content_[UUID]/sources_data.md` — template for sources
- `.tmp/content_[UUID]/lead_magnet.md` — template for content

### Step 3: Synthesis and writing

Analyze the sources provided by the user. Write the content in `.tmp/content_[UUID]/lead_magnet.md` following this structure:

1. **H1 Title**: Ultra-catchy hook
2. **Introduction**: Why this guide is essential (problem agitation)
3. **Body**: Clear steps, bullet lists, code blocks if needed
4. **Bonus/Pro-tip**: Added value section
5. **CTA H2**: Final call-to-action (use the CTA defined in step 1)

Writing rules:
- Direct and actionable tone
- No unnecessary jargon
- Every section provides concrete value
- Language adapted to the defined target

### Step 4: Validation and archiving

Present the content to the user for validation. Once approved:

```bash
cp .tmp/content_[UUID]/lead_magnet.md ${ARCHIVE_DIR}/[DESCRIPTIVE_NAME].md
```

If the user requests changes, edit `.tmp/content_[UUID]/lead_magnet.md` directly then re-validate.

### Step 5: Publish to Notion

Run the publishing script:

```bash
uv run ${CLAUDE_SKILL_DIR}/scripts/notion_creator.py --title "[TITLE]" --content "$(cat ${ARCHIVE_DIR}/[DESCRIPTIVE_NAME].md)"
```

The script:
- Converts Markdown to Notion blocks (headings, lists, code, images, callouts, dividers)
- Creates the page under parent `PAGE_ID`
- Batches 100 blocks per request
- Returns the published page URL

### Step 6: Verification

- Confirm the returned Notion URL
- Verify the page is accessible
- Save the URL in `.tmp/content_[UUID]/notion_urls.txt`

## Examples

### Example 1: Complete guide from sources
User says: "create a lead magnet about automation with Claude Code for entrepreneurs"
Actions:
1. Collect: topic=automation Claude Code, target=entrepreneurs, CTA=booking call
2. Prepare: `uv run scripts/lead_magnet_generator.py` → workspace created
3. Write: structured guide with steps, tips, code blocks
4. Validate: user approves content
5. Archive: `cp .tmp/content_xxx/lead_magnet.md lead_magnets/claude-code-entrepreneurs.md`
6. Publish: `uv run scripts/notion_creator.py --title "Guide Claude Code" --content "$(cat lead_magnets/claude-code-entrepreneurs.md)"`
Result: Notion page published, URL returned

### Example 2: Quick lead magnet from an explanation
User says: "create a value gift with this info: I want a Leboncoin scraping guide"
Actions:
1. Collect: topic=Leboncoin scraping, target=to determine, CTA=default (booking call)
2. Prepare + Write: concise guide
3. Direct publishing after validation
Result: Notion page with scraping guide

## Common errors

### Error: Notion API unauthorized
**Cause:** Invalid or expired token in `.env`
**Fix:** Regenerate the token at notion.so/my-integrations and update `NOTION_TOKEN` in `.env`

### Error: Page not found
**Cause:** Incorrect `PAGE_ID` or integration doesn't have access to the page
**Fix:** Verify the PAGE_ID and ensure the integration is invited to the parent page

### Error: Content too large
**Cause:** Content exceeds Notion's limit (2000 characters per block)
**Fix:** The script automatically splits into 100-block batches. If error persists, reduce paragraph size

### Error: uv run fails
**Cause:** Missing dependencies
**Fix:** Verify that `notion-client` and `python-dotenv` are installable via uv

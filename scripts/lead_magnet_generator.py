"""
Lead Magnet Generator - Prepare structured environment for lead magnet creation.

This module creates organized folders for lead magnet projects based on user input.
"""

import os
import argparse
import uuid


def prepare_lead_magnet():
    """
    Prepare a structured folder for a lead magnet.

    Returns:
        Path to the created folder, or None if error
    """
    try:
        # 1. Generate unique ID for this content
        content_id = str(uuid.uuid4())[:8]

        # 2. Create output directory
        output_dir = f".tmp/content_{content_id}"
        os.makedirs(output_dir, exist_ok=True)
        print(f"Created directory: {output_dir}")

        # 3. Create placeholder for sources data
        sources_path = os.path.join(output_dir, "sources_data.md")
        with open(sources_path, "w", encoding="utf-8") as f:
            f.write("# Data Sources\n\n")
            f.write("## Documents and references\n\n")
            f.write("- Add your sources, links, notes here...\n\n")
            f.write("## Research notes\n\n")
            f.write("- Key points to cover\n")
            f.write("- Golden nuggets identified\n")
        print(f"Created template: {sources_path}")

        # 4. Create placeholder for lead magnet
        lead_magnet_path = os.path.join(output_dir, "lead_magnet.md")
        with open(lead_magnet_path, "w", encoding="utf-8") as f:
            f.write("# Lead Magnet: [TITLE TO DEFINE]\n\n")
            f.write("> [!NOTE]\n")
            f.write(f"Content ID: {content_id}\n\n")
            f.write("## Suggested structure\n\n")
            f.write("### Hook (Catchy title)\n\n")
            f.write("### Introduction (Problem agitation)\n\n")
            f.write("### Body (Value content)\n\n")
            f.write("#### Step 1\n\n")
            f.write("#### Step 2\n\n")
            f.write("#### Step 3\n\n")
            f.write("### Bonus / Pro-tip\n\n")
            f.write("### CTA (Call-to-action)\n\n")
        print(f"Created template: {lead_magnet_path}")

        print(f"\n Folder ready for lead magnet creation!")
        print(f"   Location: {output_dir}")
        print(f"   Next: Edit {lead_magnet_path} with your content")
        print(f"   Add sources in {sources_path}")

        return output_dir

    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Prepare structured folders for lead magnet creation."
    )

    # No arguments needed for the simplified workflow
    args = parser.parse_args()

    prepare_lead_magnet()

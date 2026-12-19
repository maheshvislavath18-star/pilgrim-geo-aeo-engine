
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONTENT_DIR = BASE_DIR / "output" / "content"


def generate_content_drafts():
    CONTENT_DIR.mkdir(parents=True, exist_ok=True)

    drafts = [
        {
            "title": "Hair Fall: Common Questions and When to Seek Advice",
            "filename": "01-hair-fall-guide.md",
            "content": """# Hair Fall: Common Questions and When to Seek Advice

Hair shedding can have several possible causes, including stress,
nutrition, genetics, and changes in hair-care routines.

## Questions to consider
- When did the shedding begin?
- Is the shedding sudden or gradual?
- Have there been recent changes in health or routine?

## Practical hair-care habits
- Use a gentle shampoo suitable for your hair type.
- Avoid excessive heat and tight hairstyles.
- Follow a balanced diet.
- Seek advice from a qualified healthcare professional for
  persistent, sudden, or concerning hair loss.

This educational content does not diagnose or treat hair loss.
"""
        },
        {
            "title": "How to Build a Simple Hair-Care Routine",
            "filename": "02-hair-care-routine.md",
            "content": """# How to Build a Simple Hair-Care Routine

A consistent routine can help maintain hair and scalp cleanliness.

## Basic routine
1. Choose a shampoo suitable for your scalp.
2. Use conditioner on hair lengths when needed.
3. Avoid excessive heat styling.
4. Handle wet hair gently.
5. Review products if irritation occurs.

There is no single routine that works for everyone.
"""
        },
        {
            "title": "Hair Oils and Ingredients: Questions to Ask",
            "filename": "03-hair-oils-guide.md",
            "content": """# Hair Oils and Ingredients: Questions to Ask

Hair oils and cosmetic ingredients are frequently discussed
in hair-care communities.

## Before choosing a product
- Check the full ingredient list.
- Understand the intended cosmetic use.
- Follow product directions.
- Patch-test new products according to label guidance.
- Stop use if irritation occurs.

Cosmetic products should not be presented as guaranteed
treatments for hair loss or hair regrowth.
"""
        }
    ]

    for draft in drafts:
        path = CONTENT_DIR / draft["filename"]
        if not path.exists():
            path.write_text(draft["content"], encoding="utf-8")

    return len(drafts)

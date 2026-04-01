"""
YouTube Automation — Script Templates
Pre-defined structures for different video formats.
"""

from dataclasses import dataclass


@dataclass
class ScriptSection:
    name: str
    description: str
    duration_pct: float  # percentage of total duration


# ── Template Library ──
TEMPLATES = {
    "listicle": {
        "name": "Listicle",
        "description": "Numbered list format — great for tools, tips, and rankings.",
        "sections": [
            {"name": "Hook", "description": "Attention-grabbing opener with a bold claim or question", "duration_pct": 5},
            {"name": "Intro", "description": "Channel intro, topic overview, promise of value", "duration_pct": 10},
            {"name": "List Items", "description": "Numbered items with examples and insights", "duration_pct": 65},
            {"name": "Bonus / Honorable Mentions", "description": "Extra value that exceeds expectations", "duration_pct": 10},
            {"name": "CTA + Outro", "description": "Call to action, subscribe prompt, next video teaser", "duration_pct": 10},
        ],
    },
    "tutorial": {
        "name": "Tutorial",
        "description": "Step-by-step guide format — educational and practical.",
        "sections": [
            {"name": "Hook", "description": "Show the end result to hook viewers", "duration_pct": 5},
            {"name": "Prerequisites", "description": "What viewers need before starting", "duration_pct": 5},
            {"name": "Step-by-Step Walkthrough", "description": "Detailed steps with screen recordings", "duration_pct": 70},
            {"name": "Common Mistakes", "description": "Pitfalls to avoid", "duration_pct": 10},
            {"name": "CTA + Outro", "description": "Encourage practice, link resources, subscribe", "duration_pct": 10},
        ],
    },
    "story": {
        "name": "Story",
        "description": "Narrative-driven format — builds emotional connection.",
        "sections": [
            {"name": "Cold Open", "description": "Start in the middle of the action", "duration_pct": 8},
            {"name": "Setup / Context", "description": "Background and character introduction", "duration_pct": 15},
            {"name": "Rising Action", "description": "Build tension, present challenges", "duration_pct": 30},
            {"name": "Climax / Key Insight", "description": "The turning point or main revelation", "duration_pct": 25},
            {"name": "Resolution + Lesson", "description": "What was learned, takeaway for viewers", "duration_pct": 12},
            {"name": "CTA + Outro", "description": "Engage community, subscribe, next story preview", "duration_pct": 10},
        ],
    },
    "review": {
        "name": "Review",
        "description": "Product or tool review format — balanced and informative.",
        "sections": [
            {"name": "Hook", "description": "Bold verdict preview to retain viewers", "duration_pct": 5},
            {"name": "Overview", "description": "What the product/tool is and who it's for", "duration_pct": 10},
            {"name": "Pros", "description": "What works well — demo with examples", "duration_pct": 25},
            {"name": "Cons", "description": "Honest downsides and limitations", "duration_pct": 20},
            {"name": "Comparison", "description": "How it stacks against alternatives", "duration_pct": 20},
            {"name": "Final Verdict + CTA", "description": "Rating, recommendation, affiliate/link", "duration_pct": 20},
        ],
    },
}


def get_template(style: str) -> dict:
    """Get a script template by style name."""
    return TEMPLATES.get(style, TEMPLATES["listicle"])


def list_templates() -> list[str]:
    """Return available template names."""
    return list(TEMPLATES.keys())

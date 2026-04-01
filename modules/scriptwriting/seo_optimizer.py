"""
YouTube Automation — SEO Optimizer
Optimizes video titles, descriptions, and tags for YouTube search ranking.
"""

from utils.logger import get_logger

logger = get_logger(__name__)


class SEOOptimizer:
    """Optimizes script metadata (title, description, tags) for YouTube SEO."""

    def __init__(self, settings):
        self.settings = settings

    def optimize(self, script_data: dict) -> dict:
        """
        Enhance script output with SEO-optimized metadata.

        Args:
            script_data: Dict from ScriptGenerator.generate() with keys: script, title, etc.

        Returns:
            Updated dict with added SEO metadata.
        """
        logger.info("Optimizing SEO metadata")

        title = script_data.get("title", "")
        script = script_data.get("script", "")

        optimized_title = self._optimize_title(title)
        description = self._generate_description(title, script)
        tags = self._generate_tags(title, script)
        seo_score = self._calculate_seo_score(optimized_title, description, tags)

        script_data.update({
            "seo_title": optimized_title,
            "seo_description": description,
            "seo_tags": tags,
            "seo_score": seo_score,
        })

        logger.info(f"SEO Score: {seo_score}/100")
        return script_data

    def _optimize_title(self, title: str) -> str:
        """Optimize title for click-through rate and search ranking."""
        # Rules: 60 chars max, include primary keyword, add power words
        optimized = title.strip()
        if len(optimized) > 60:
            optimized = optimized[:57] + "..."

        # TODO: Use LLM to generate title variations and pick the best
        return optimized

    def _generate_description(self, title: str, script: str) -> str:
        """Generate an SEO-friendly video description."""
        # First 150 chars are critical (shown in search results)
        first_line = f"In this video, we dive deep into {title}. "
        timestamps = "⏱️ Timestamps:\n0:00 - Introduction\n"
        cta = "\n🔔 Subscribe for more content!\n👍 Like if you found this helpful\n💬 Comment with your thoughts"
        links = "\n\n📎 Resources mentioned:\n- [Link 1]\n- [Link 2]"

        return first_line + "\n\n" + timestamps + cta + links

    def _generate_tags(self, title: str, script: str) -> list[str]:
        """Generate relevant YouTube tags."""
        # Extract keywords from title and script
        words = title.lower().split()
        tags = [title.lower()]

        # Add variations
        for word in words:
            if len(word) > 3:
                tags.append(word)

        # Add common related tags
        tags.extend(["tutorial", "guide", "2026", "tips", "how to"])

        # YouTube allows up to 500 chars of tags
        return tags[:30]

    def _calculate_seo_score(self, title: str, description: str, tags: list[str]) -> int:
        """Calculate an SEO score from 0-100."""
        score = 0

        # Title length (optimal: 40-60 chars)
        if 40 <= len(title) <= 60:
            score += 25
        elif len(title) <= 70:
            score += 15

        # Description length (optimal: 200+ chars)
        if len(description) >= 200:
            score += 25
        elif len(description) >= 100:
            score += 15

        # Tag count (optimal: 10-20)
        if 10 <= len(tags) <= 20:
            score += 25
        elif len(tags) >= 5:
            score += 15

        # Has timestamps
        if "0:00" in description:
            score += 15

        # Has CTA
        if "subscribe" in description.lower():
            score += 10

        return min(score, 100)

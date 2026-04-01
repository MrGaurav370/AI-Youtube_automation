"""
YouTube Automation — Script Generator
LLM-powered script generation with configurable tone, length, and style.
"""

import json
from pathlib import Path

import google.generativeai as genai

from .templates import get_template
from utils.logger import get_logger

logger = get_logger(__name__)

# Length presets (target word count)
LENGTH_MAP = {
    "short": 600,    # ~3-5 minutes
    "medium": 1500,  # ~8-12 minutes
    "long": 2800,    # ~15-20 minutes
}


class ScriptGenerator:
    """Generates YouTube video scripts using Google Gemini LLMs."""

    def __init__(self, settings):
        self.settings = settings
        self.api_key = settings.gemini_api_key
        self.model_name = settings.gemini_model
        
        # Configure Gemini
        if self.api_key:
            genai.configure(api_key=self.api_key)
        else:
            logger.warning("No GEMINI_API_KEY found! Scripts may fail to generate unless configured natively.")

    def generate(
        self,
        topic: str,
        tone: str = "casual",
        length: str = "medium",
        style: str = "listicle",
        custom_instructions: str = "",
    ) -> dict:
        """
        Generate a complete YouTube script.

        Args:
            topic: Video topic or title.
            tone: Writing tone (professional, casual, educational, entertaining).
            length: Target length (short, medium, long).
            style: Video format (listicle, tutorial, story, review).
            custom_instructions: Additional instructions for the LLM.

        Returns:
            Dict with keys: script, title, description, tags, output_path.
        """
        logger.info(f"Generating {length} {style} script for: {topic}")

        template = get_template(style)
        word_count = LENGTH_MAP.get(length, 1500)

        prompt = self._build_prompt(topic, tone, word_count, template, custom_instructions)

        # Call Gemini API with retry for rate limits
        script_text = None
        max_retries = 3
        for attempt in range(max_retries):
            try:
                logger.info(f"Connecting to Gemini via model: {self.model_name} (attempt {attempt + 1}/{max_retries})")
                model = genai.GenerativeModel(model_name=self.model_name)
                response = model.generate_content(prompt)
                script_text = response.text
                logger.debug("Successfully received response from Gemini")
                break
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "quota" in error_str.lower() or "resource" in error_str.lower():
                    import time
                    wait_time = 35 * (attempt + 1)
                    logger.warning(f"Rate limited on attempt {attempt + 1}. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"Failed to generate script via Gemini: {e}")
                    break
        
        if script_text is None:
            logger.warning("All Gemini attempts failed. Falling back to placeholder script generation.")
            script_text = self._generate_placeholder(topic, tone, template, word_count)

        # Save to file
        import re
        output_dir = Path("output/scripts")
        output_dir.mkdir(parents=True, exist_ok=True)
        sanitized = re.sub(r'[^a-z0-9_]', '', topic.lower().replace(" ", "_"))
        safe_name = str(sanitized)[:50]
        output_path = output_dir / f"{safe_name}.txt"
        output_path.write_text(script_text, encoding="utf-8")

        logger.info(f"Script saved to: {output_path}")

        return {
            "script": script_text,
            "title": topic,
            "word_count": len(script_text.split()) if script_text else 0,
            "output_path": str(output_path),
        }

    def _build_prompt(self, topic: str, tone: str, word_count: int, template: dict, custom: str) -> str:
        """Construct the LLM prompt."""
        sections = ", ".join(s['name'] for s in template["sections"])
        return f"""You are a professional YouTube voiceover scriptwriter.

Write a COMPLETE spoken-word script about: "{topic}"

Tone: {tone}
Target word count: {word_count}
Flow: {sections}

ABSOLUTE RULES — FOLLOW THESE EXACTLY:
1. Output ONLY the words that will be spoken aloud. Nothing else.
2. Do NOT include any headers, section titles, labels, or formatting like "Hook:", "Intro:", "##", "**", etc.
3. Do NOT include any stage directions like "(music plays)", "(pause)", or "(outro)".
4. Do NOT use markdown, asterisks, brackets, or any other formatting characters.
5. Write it as one continuous, natural monologue — paragraph after paragraph — as if someone is reading it directly into a microphone.
6. Start with a compelling opening line. Use smooth transitions between ideas. End with a strong call-to-action.
7. Include specific examples, numbers, and real-world references to make it engaging.
{f'Additional instructions: {custom}' if custom else ''}

Begin the spoken script now:
"""

    def _generate_placeholder(self, topic: str, tone: str, template: dict, word_count: int) -> str:
        """Generate a placeholder script for demonstration (plain spoken text)."""
        lines = [f"Welcome to this video about {topic}.\n"]
        for section in template["sections"]:
            lines.append(f"{section['description']}.")
            lines.append(f"This section covers approximately {word_count // len(template['sections'])} words in a {tone} tone.\n")
        lines.append("Thanks for watching! Don't forget to like, subscribe, and hit the bell icon for more content.")
        return "\n".join(lines)

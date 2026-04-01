from modules.video.asset_manager import AssetManager
from pathlib import Path
import os

# Mock settings
class MockSettings:
    raw_materials_dir = "raw_materials"

settings = MockSettings()
am = AssetManager(settings)

# Create a dummy asset for testing if it doesn't exist
test_asset = Path("raw_materials/ai_tech.png")
if not test_asset.exists():
    test_asset.touch()

topics = ["Artificial Intelligence", "AI Agents", "Unknown Topic"]

print("--- Fuzzy Matching Test ---")
for t in topics:
    res = am.get_background_for_topic(t)
    print(f"Topic: '{t}' -> Result: {res}")

# Cleanup dummy asset
# test_asset.unlink()

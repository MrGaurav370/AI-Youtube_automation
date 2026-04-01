import os, requests
from dotenv import load_dotenv
load_dotenv('.env')

def test(name, url, headers=None, params=None):
    try:
        r = requests.get(url, headers=headers, params=params, timeout=10)
        return r.status_code, r.text[:200]
    except Exception as e:
        return 'ERROR', str(e)

with open("api_report.txt", "w", encoding="utf-8") as f:
    f.write("--- API HEALTH CHECK ---\n")
    
    gemini_key = os.getenv('GEMINI_API_KEY')
    g_status, g_msg = test('Gemini', f'https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}')
    f.write(f"[Gemini] Status: {g_status} | Response: {g_msg.strip()}\n")

    yt_key = os.getenv('YOUTUBE_API_KEY')
    y_status, y_msg = test('YouTube', 'https://www.googleapis.com/youtube/v3/videos', params={'part':'snippet', 'chart':'mostPopular', 'key': yt_key})
    f.write(f"[YouTube] Status: {y_status} | Response: {y_msg.strip()}\n")

    el_key = os.getenv('ELEVENLABS_API_KEY')
    e_status, e_msg = test('ElevenLabs', 'https://api.elevenlabs.io/v1/user', headers={'xi-api-key': el_key})
    f.write(f"[ElevenLabs] Status: {e_status} | Response: {e_msg.strip()}\n")

    # Local Render Test
    try:
        # 3. Render Module Test
        print("\n[3] Testing Video Render Module...")
        render_data = {
            "topic": "Space Exploration",
            "script": "Segment 1 testing.\n\nSegment 2 testing.",
            "audio_path": ""
        }
        r = requests.post("http://127.0.0.1:8000/api/modules/render", json=render_data, timeout=5)
        f.write(f"[Local Render API] Status: {r.status_code} | Response: {r.text.strip()}\n")
    except Exception as e:
        f.write(f"[Local Render API] Error: {str(e)}\n")

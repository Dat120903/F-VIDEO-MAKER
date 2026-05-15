import json
import os
import sys
from sora_tool.core.sora_api_adapter import SoraApiAdapter
import asyncio

COOKIE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "auth", "sora_1_cookies.json")

def main():
    client = SoraApiAdapter()
    client.authenticate(COOKIE_FILE)
    
    # EXACT payload from capture
    exact_payload = {
        "kind": "video",
        "prompt": "1 cô gái đi chơi với đôi giày này",
        "title": None,
        "orientation": "portrait",
        "size": "small",
        "n_frames": 300,
        "inpaint_items": [
            {
            "kind": "file",
            "file_id": "file_000000000e8871f5aa18a80a3763b05c",
            "frames": None,
            "entity": None
            }
        ],
        "remix_target_id": None,
        "reroll_target_id": None,
        "project_config": None,
        "trim_config": None,
        "metadata": None,
        "cameo_ids": None,
        "cameo_replacements": None,
        "model": "sy_8",
        "style_id": None,
        "audio_caption": None,
        "audio_transcript": None,
        "video_caption": None,
        "storyboard_id": None,
        "nsamples": 2
    }
    
    session = client._get_session()
    headers = client._get_headers()
    
    headers.update({
        "User-Agent": "ChatGPT/1.2024.162 (iOS 17.5.1; iPhone15,2)",
        "OpenAI-App-Version": "1.2024.162",
        "OpenAI-Platform": "ios",
    })
    
    # Remove sec-ch headers since iOS doesn't have them
    headers.pop('Sec-Ch-Ua', None)
    headers.pop('Sec-Ch-Ua-Mobile', None)
    headers.pop('Sec-Ch-Ua-Platform', None)
    
    print("Sending exact payload...")
    try:
        print("Running token extractor...")
        res = subprocess.run(["python", r"C:\Users\thanh\AIVideo\sora_tool\core\sentinel_extractor.py"], capture_output=True, text=True)
        out = res.stdout
        token = None
        if "TOKEN:" in out:
            token = out.split("TOKEN:")[1].strip()
        if not token:
            print("Failed to get token via Playwright")
            token = ""
    except Exception as e:
        print("Error running script:", e)
        token = ""

    # Assuming the token needs to be added to headers, for example, as Authorization
    # This part is an interpretation as the provided edit had a syntax error.
    # If the token is meant to replace an existing header or be used differently,
    # this would need adjustment based on the actual requirement.
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    resp = session.post(
        "https://sora.chatgpt.com/backend/nf/bulk_create",
        headers=headers,
        json=exact_payload
    )
    
    print(f"Status: {resp.status_code}")
    print(f"Response: {resp.text}")

if __name__ == "__main__":
    main()
```

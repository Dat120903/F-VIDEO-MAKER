import json
import base64
import time
import hashlib
from typing import Dict, Optional

class SentinelTokenGenerator:
    """Helper to generate OpenAI Sentinel Proof-of-Work tokens."""
    
    def __init__(self, session):
        self.session = session
        
    def get_challenge(self) -> Optional[Dict]:
        """Fetch the PoW challenge from the API."""
        try:
            # We must send a POST to /backend-api/sentinel/req
            # The body is usually an empty dict or specific telemetry
            resp = self.session.post(
                "https://chatgpt.com/backend-api/sentinel/req",
                json={},
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                if "proofofwork" in data:
                    return data["proofofwork"]
        except Exception as e:
            print(f"[Sentinel] Failed to fetch challenge: {e}")
        return None
        
    def generate_token(self, challenge: Dict) -> str:
        """Dynamically generate the PoW token."""
        seed = challenge.get("seed")
        diff = challenge.get("difficulty")
        if not seed or not diff:
            return ""
            
        print(f"[Sentinel] Solving PoW (seed={seed}, target={diff})...")
        
        # This is a simplified example based on known ChatGPT PoW algorithms
        # The exact implementation might need tweaking based on the latest JS logic
        import hashlib
        target_bytes = bytes.fromhex(diff)
        
        # Start nonce at 0
        nonce = 0
        start_time = time.time()
        
        # Generate the base array that matches what the JS client sends
        # The last element is the nonce
        config = [
            2080, # Config version
            time.strftime("%a %b %d %Y %H:%M:%S GMT%z (%Z)"),
            4294967296, # Int max
            0, # Screen info usually
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "https://chatgpt.com",
            None,
            "en-US",
            "en-US",
            33,
            "webkitGetUserMedia-function",
            "__reactResources$...",
            "onwheel",
            12345.6,
            "13be6147-c407-42fd-a461-2ce8bbe3873a", # session ID
            "",
            12,
            time.time() * 1000,
            0,0,0,0,0,0,
            nonce # The index to increment!
        ]
        
        # Let's just use the JS hash finding mechanism
        # For open-source compatibility we use SHA3-512
        while True:
            config[-1] = nonce
            payload = json.dumps(config, separators=(',', ':'))
            
            # Combine seed and payload
            data = seed.encode() + payload.encode()
            
            # The chatgpt algorithm usually hashes the seed concatenated with the payload
            hash_val = hashlib.sha3_512(data).digest()
            
            # Check if hash meets difficulty
            # Difficulty is a hex string, e.g., '0a2f77'
            is_valid = True
            for i in range(len(target_bytes)):
                if hash_val[i] > target_bytes[i]:
                    is_valid = False
                    break
                elif hash_val[i] < target_bytes[i]:
                    break
                    
            if is_valid:
                print(f"[Sentinel] Solved in {time.time() - start_time:.2f}s (nonce={nonce})")
                break
                
            nonce += 1
            if nonce > 1000000: # Safety break
                print("[Sentinel] Failed to solve within 1M iter")
                break
                
        # Encode to token format
        b64_payload = base64.b64encode(json.dumps(config, separators=(',', ':')).encode()).decode()
        # Custom base64 without padding often used:
        b64_payload = b64_payload.replace('+', '-').replace('/', '_').rstrip('=')
        
        # Note: 'gAAAAAB' is typical Fernet format, but we just package it as JSON
        # The true JS code uses a complex encryption if challenged, 
        # but often just Base64 of the array works for simple PoW.
        final_token = json.dumps({"p": "gAAAAAB" + b64_payload})
        return final_token

if __name__ == "__main__":
    import requests
    s = requests.Session()
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "oai-language": "en-US",
        "accept": "*/*"
    })
    
    gen = SentinelTokenGenerator(s)
    
    print("[Test] Requesting PoW challenge from /backend-api/sentinel/req ...")
    resp = s.post("https://chatgpt.com/backend-api/sentinel/req", json={})
    print("Status:", resp.status_code)
    try:
        data = resp.json()
        print("Response:", json.dumps(data, indent=2))
        if "proofofwork" in data:
            token = gen.generate_token(data["proofofwork"])
            print("Generated Token:", token)
            print("Length:", len(token))
    except Exception as e:
        print("Error:", e, resp.text)

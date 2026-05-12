import asyncio
import aiohttp
import json

VEO3_GENERATE_URL = 'https://aisandbox-pa.googleapis.com/v1/video:batchAsyncGenerateVideoText'
TOKEN_FILE = 'sora_tool/accounts/veo3_session.json'

async def test_veo3_api():
    # Load token
    with open(TOKEN_FILE, 'r') as f:
        session_data = json.load(f)
    
    token = session_data['bearer_token']
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json',
        'Origin': 'https://labs.google',
        'Referer': 'https://labs.google/'
    }
    
    # Use snake_case as Google's API expects
    payload = {
        'client_context': {
            'session_id': 'test-session-001',
            'project_id': ''
        },
        'requests': [{
            'prompt': 'A beautiful sunset over the ocean',
            'aspect_ratio': 'ASPECT_RATIO_16_9',  # Enum format
            'seed': 12345,
            'video_model_key': 'veo_3_1_t2v_fast_ultra'
        }]
    }
    
    print('Testing Veo3 API...')
    print(f'URL: {VEO3_GENERATE_URL}')
    print(f'Token (first 50 chars): {token[:50]}...')
    print(f'Payload: {json.dumps(payload, indent=2)}')
    
    async with aiohttp.ClientSession() as session:
        async with session.post(VEO3_GENERATE_URL, json=payload, headers=headers) as resp:
            print(f'\nResponse Status: {resp.status}')
            text = await resp.text()
            print(f'Response: {text[:1000]}')
            
            if resp.status == 200:
                print('\nAPI WORKS!')
            elif resp.status == 401:
                print('\nToken expired - need to refresh')
            else:
                print('\nAPI Error')

if __name__ == '__main__':
    asyncio.run(test_veo3_api())

import asyncio
from sora_tool.core.sora_api_adapter import SoraApiAdapter
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--window-size=1920,1080', '--disable-blink-features=AutomationControlled'])
        context = await browser.new_context(storage_state=r'C:\Users\thanh\AIVideo\auth\sora_1_cookies.json')
        
        sentinel_token = None
        target_payload = None
        target_headers = None
        
        async def handle_route(route):
            nonlocal sentinel_token, target_payload, target_headers
            
            if 'sentinel/req' in route.request.url and 'openai-sentinel-token' in route.request.headers:
                sentinel_token = route.request.headers['openai-sentinel-token']
                
            if 'backend/nf/create' in route.request.url:
                target_payload = route.request.post_data
                target_headers = route.request.headers
                if sentinel_token:
                    target_headers['openai-sentinel-token'] = sentinel_token
                await route.abort()
            else:
                await route.continue_()

        await context.route('**/*', handle_route)
        page = await context.new_page()
        
        try:
            await page.goto('https://sora.chatgpt.com/drafts', timeout=15000)
            
            # Since evaluate fetch doesn't attach authorization, we add it explicitly.
            client = SoraApiAdapter()
            client.authenticate(r'C:\Users\thanh\AIVideo\auth\sora_1_cookies.json')
            headers_dict = client._get_headers()
            auth_token = headers_dict.get('Authorization') or headers_dict.get('authorization')
            
            await page.evaluate(f'''() => {{
                fetch('/backend/nf/create', {{
                    method: 'POST',
                    headers: {{
                        'content-type': 'application/json',
                        'authorization': '{auth_token}'
                    }},
                    body: JSON.stringify({{"kind":"video","prompt":"A beautiful cinematic shot of ocean waves","title":null,"orientation":"landscape","size":"small","n_frames":300,"inpaint_items":[],"remix_target_id":null,"reroll_target_id":null,"project_config":null,"trim_config":null,"metadata":null,"cameo_ids":null,"cameo_replacements":null,"model":"sy_8","style_id":null,"audio_caption":null,"audio_transcript":null,"video_caption":null,"storyboard_id":null}})
                }}).catch(e => console.log(e));
            }}''')
            
            for _ in range(20):
                if target_payload: break
                await asyncio.sleep(0.5)
        except Exception as e:
            pass
            
        await browser.close()
        
        if target_payload:
            import curl_cffi.requests
            session = curl_cffi.requests.Session(impersonate='chrome120')
            h = dict(target_headers)
            if 'content-length' in h: del h['content-length']
            client = SoraApiAdapter()
            client.authenticate(r'C:\Users\thanh\AIVideo\auth\sora_1_cookies.json')
            headers_dict = client._get_headers()
            auth = headers_dict.get('Authorization') or headers_dict.get('authorization')
            if auth:
                h['authorization'] = auth
            
            print('Sending via curl_cffi...')
            resp = session.post(
                'https://sora.chatgpt.com/backend/nf/create',
                headers=h,
                data=target_payload.encode('utf-8')
            )
            print('Status:', resp.status_code)
            print('Response:', resp.text[:1000])

if __name__ == '__main__':
    asyncio.run(run())

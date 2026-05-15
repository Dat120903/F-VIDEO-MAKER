import asyncio
import json
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--window-size=1920,1080', '--disable-blink-features=AutomationControlled'])
        context = await browser.new_context(storage_state=r'C:\Users\thanh\AIVideo\auth\sora_1_cookies.json')
        
        test_success = False
        
        async def handle_route(route):
            if 'backend/nf/create' in route.request.url:
                print('\n>>> POST Request: intercepted create')
                try:
                    # Let the browser send the request, but we swap the payload out for our exact python payload!
                    our_payload = {
                        "kind":"video",
                        "prompt":"A beautiful cinematic shot of ocean waves",
                        "title":None,
                        "orientation":"landscape",
                        "size":"small",
                        "n_frames":300,
                        "inpaint_items":[],
                        "remix_target_id":None,
                        "reroll_target_id":None,
                        "project_config":None,
                        "trim_config":None,
                        "metadata":None,
                        "cameo_ids":None,
                        "cameo_replacements":None,
                        "model":"sy_8",
                        "style_id":None,
                        "audio_caption":None,
                        "audio_transcript":None,
                        "video_caption":None,
                        "storyboard_id":None
                    }
                    
                    print('Sending request directly from browser with our custom payload...')
                    await route.continue_(post_data=json.dumps(our_payload))
                except Exception as e:
                    print('Route modification err:', e)
                    await route.continue_()
            else:
                await route.continue_()

        await context.route('**/*', handle_route)
        page = await context.new_page()
        
        # Capture response
        async def handle_response(response):
            nonlocal test_success
            if 'backend/nf/create' in response.url and response.request.method == 'POST':
                print('\n>>> RESPONSE from /create:', response.status)
                body = await response.text()
                print('Body:', body[:1000])
                test_success = True
                
        page.on('response', handle_response)
        
        try:
            print('Navigating to Sora...')
            await page.goto('https://sora.chatgpt.com/drafts', timeout=15000)
            
            # Since evaluate fetch doesn't attach authorization, we don't use evaluate. We just wait for the user to click.
            # But wait, we can just grab auth from localStorage or cookies to inject!
            # No, let's just let the user click CREATE manually on the UI so all browser states are perfect!
            print('=========================================')
            print('PLEASE TRY GENERATING A VIDEO IN THE BROWSER NOW (1 DOLLAR BILL)')
            print('=========================================')
            
            for _ in range(120): # wait 60 seconds
                if test_success: break
                await asyncio.sleep(0.5)
        except Exception as e:
            print(e)
            
        await browser.close()

if __name__ == '__main__':
    asyncio.run(run())

"""
Test script: Inspect the Settings menu DOM and try to change video count to 2.
Also test the polling/progress detection on existing cards.
"""

import asyncio
import json
import os
import sys
import time

COOKIE_FILE = r"c:\Users\thanh\AIVideo\auth\sora_a_cookies.json"
SORA_URL = "https://sora.chatgpt.com/drafts"
LOG_FILE = r"c:\Users\thanh\AIVideo\test_settings_result.txt"

def log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line, flush=True)

async def main():
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        f.write('')
    
    from playwright.async_api import async_playwright
    
    log("=" * 60)
    log("SETTINGS & POLLING TEST")
    log("=" * 60)
    
    pw = await async_playwright().start()
    browser = await pw.chromium.launch(
        headless=False,
        args=["--disable-blink-features=AutomationControlled", "--no-first-run"]
    )
    
    cookies = []
    try:
        with open(COOKIE_FILE, 'r', encoding='utf-8') as f:
            raw = json.load(f)
        raw_cookies = raw.get('cookies', raw) if isinstance(raw, dict) else raw
        for c in raw_cookies:
            if not isinstance(c, dict): continue
            cookie = {"name": c.get("name"), "value": c.get("value"), "domain": c.get("domain", ".chatgpt.com"), "path": c.get("path", "/")}
            ev = c.get("expirationDate") or c.get("expiry") or c.get("expires")
            if ev and float(ev) > 0: cookie["expires"] = float(ev)
            if c.get("secure") is not None: cookie["secure"] = bool(c["secure"])
            if c.get("httpOnly") is not None: cookie["httpOnly"] = bool(c["httpOnly"])
            if c.get("sameSite"):
                ss = str(c["sameSite"]).lower()
                if "no_restriction" in ss: ss = "none"
                cookie["sameSite"] = {"lax":"Lax","strict":"Strict","none":"None"}.get(ss, "Lax")
            cookies.append(cookie)
        log(f"Loaded {len(cookies)} cookies")
    except Exception as e:
        log(f"ERROR: {e}")
        return
    
    context = await browser.new_context(
        viewport={"width": 1280, "height": 720},
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    )
    if cookies: await context.add_cookies(cookies)
    page = await context.new_page()
    
    log("Navigating to Sora...")
    await page.goto(SORA_URL, wait_until="domcontentloaded")
    await asyncio.sleep(5)
    
    # Close popup
    try:
        close_btn = await page.query_selector('button:has-text("Close")')
        if close_btn:
            await close_btn.click()
            await asyncio.sleep(1)
    except: pass
    
    # Wait for textarea
    for i in range(10):
        ta = await page.query_selector('textarea')
        if ta: break
        await asyncio.sleep(1)
    
    if not ta:
        log("ERROR: No textarea!")
        await browser.close()
        await pw.stop()
        return
    
    log("Textarea found!")
    
    # ========== PART 1: OPEN SETTINGS MENU & DUMP FULL DOM ==========
    log("\n" + "=" * 60)
    log("PART 1: SETTINGS MENU DOM INSPECTION")
    log("=" * 60)
    
    # Find and click settings button
    settings_btn_result = await page.evaluate('''() => {
        const allButtons = Array.from(document.querySelectorAll('button')).filter(b => {
            const rect = b.getBoundingClientRect();
            return rect.width > 0 && rect.height > 0;
        });
        
        const submitPath = Array.from(document.querySelectorAll("path")).find(p => 
            (p.getAttribute('d') || '').startsWith('M11.293 5.293'));
        let submitBtn = submitPath ? submitPath.closest('button') : null;
        if (!submitBtn) {
            submitBtn = allButtons.find(b => {
                const sr = b.querySelector('span.sr-only');
                return sr && sr.textContent.toLowerCase().includes('video');
            });
        }
        
        if (!submitBtn) return {error: "No submit button"};
        
        const submitRect = submitBtn.getBoundingClientRect();
        let settingsBtn = null;
        let minDist = Infinity;
        for (let b of allButtons) {
            if (b === submitBtn) continue;
            const r = b.getBoundingClientRect();
            if (Math.abs(r.y - submitRect.y) < 30 && r.right <= submitRect.left + 10) {
                const d = submitRect.left - r.right;
                if (d >= -10 && d < minDist) { minDist = d; settingsBtn = b; }
            }
        }
        
        if (!settingsBtn) return {error: "No settings button"};
        const sr = settingsBtn.getBoundingClientRect();
        return {x: Math.round(sr.x + sr.width/2), y: Math.round(sr.y + sr.height/2)};
    }''')
    
    if settings_btn_result.get('error'):
        log(f"ERROR: {settings_btn_result['error']}")
    else:
        log(f"Clicking Settings at ({settings_btn_result['x']}, {settings_btn_result['y']})")
        await page.mouse.click(settings_btn_result['x'], settings_btn_result['y'])
        await asyncio.sleep(1)
        
        # DUMP FULL MENU HTML
        menu_html = await page.evaluate('''() => {
            const menu = document.querySelector('[role="menu"], [data-radix-menu-content]');
            if (!menu) return "NO MENU FOUND";
            return menu.outerHTML;
        }''')
        
        dump_path = os.path.join(os.environ.get('TEMP', '.'), 'sora_settings_menu.html')
        with open(dump_path, 'w', encoding='utf-8') as f:
            f.write(menu_html)
        log(f"Menu HTML saved to {dump_path} ({len(menu_html)} chars)")
        
        # Dump menu items with detailed structure
        menu_items = await page.evaluate('''() => {
            const menu = document.querySelector('[role="menu"], [data-radix-menu-content]');
            if (!menu) return [];
            
            const items = Array.from(menu.querySelectorAll('[role="menuitem"]'));
            return items.map((item, idx) => {
                const children = Array.from(item.children);
                const childTexts = children.map(c => ({
                    tag: c.tagName,
                    text: (c.textContent || '').trim(),
                    role: c.getAttribute('role') || '',
                    classes: (c.className || '').substring(0, 60),
                    childCount: c.children.length,
                    childrenDetails: Array.from(c.children).map(gc => ({
                        tag: gc.tagName,
                        text: (gc.textContent || '').trim(),
                        role: gc.getAttribute('role') || '',
                        classes: (gc.className || '').substring(0, 40),
                        isSelected: gc.getAttribute('aria-checked') === 'true' || gc.getAttribute('data-state') === 'checked',
                    }))
                }));
                
                return {
                    idx,
                    text: (item.textContent || '').trim().substring(0, 80),
                    role: item.getAttribute('role'),
                    hasSubmenu: item.getAttribute('aria-haspopup') === 'true',
                    childCount: item.children.length,
                    children: childTexts,
                    outerHTML: item.outerHTML.substring(0, 200),
                };
            });
        }''')
        
        log(f"\nFound {len(menu_items)} menu items:")
        for item in menu_items:
            log(f"\n  MenuItem #{item['idx']}: \"{item['text']}\"")
            log(f"    hasSubmenu: {item['hasSubmenu']}, childCount: {item['childCount']}")
            for ci, child in enumerate(item.get('children', [])):
                log(f"    Child #{ci}: tag={child['tag']} text=\"{child['text']}\" childCount={child['childCount']}")
                for gi, gc in enumerate(child.get('childrenDetails', [])):
                    log(f"      Grandchild #{gi}: tag={gc['tag']} text=\"{gc['text']}\" selected={gc.get('isSelected', False)} role={gc['role']}")
        
        # Now try clicking on "Videos" menuitem to expand it
        log("\n--- Trying to click 'Videos' menuitem ---")
        videos_item_result = await page.evaluate('''() => {
            const menu = document.querySelector('[role="menu"], [data-radix-menu-content]');
            if (!menu) return {error: "No menu"};
            
            const items = Array.from(menu.querySelectorAll('[role="menuitem"]'));
            const videosItem = items.find(i => (i.textContent || '').toLowerCase().includes('video'));
            if (!videosItem) return {error: "No Videos menuitem found"};
            
            const rect = videosItem.getBoundingClientRect();
            return {
                text: (videosItem.textContent || '').trim(),
                x: Math.round(rect.x + rect.width/2),
                y: Math.round(rect.y + rect.height/2),
                w: Math.round(rect.width),
                h: Math.round(rect.height)
            };
        }''')
        
        log(f"Videos item: {json.dumps(videos_item_result, ensure_ascii=False)}")
        
        if not videos_item_result.get('error'):
            # Click on Videos
            await page.mouse.click(videos_item_result['x'], videos_item_result['y'])
            await asyncio.sleep(1)
            
            # Check what happened - did a submenu appear?
            submenu_result = await page.evaluate('''() => {
                // Check for any new menu/popover
                const menus = Array.from(document.querySelectorAll('[role="menu"], [data-radix-menu-content], [role="listbox"], [role="radiogroup"]'));
                const result = menus.map(m => ({
                    role: m.getAttribute('role'),
                    itemCount: m.children.length,
                    html: m.outerHTML.substring(0, 500),
                    items: Array.from(m.querySelectorAll('[role="menuitem"], [role="menuitemradio"], [role="option"], button, div')).slice(0, 10).map(el => ({
                        tag: el.tagName,
                        role: el.getAttribute('role') || '',
                        text: (el.textContent || '').trim().substring(0, 40),
                        checked: el.getAttribute('aria-checked') || el.getAttribute('data-state') || '',
                    }))
                }));
                return result;
            }''')
            
            log(f"\nAfter clicking Videos, menus found: {len(submenu_result)}")
            for mi, m in enumerate(submenu_result):
                log(f"  Menu #{mi}: role={m['role']}, items={m['itemCount']}")
                for item in m.get('items', []):
                    log(f"    - [{item['role']}] \"{item['text']}\" checked={item.get('checked', '')}")
                log(f"    HTML: {m.get('html', '')[:200]}")

        # Close menus
        await page.keyboard.press("Escape")
        await asyncio.sleep(0.5)
        await page.keyboard.press("Escape")
        await asyncio.sleep(0.5)
    
    # ========== PART 2: INSPECT EXISTING CARDS FOR POLLING ==========
    log("\n" + "=" * 60)
    log("PART 2: POLLING / CARD STATUS INSPECTION")
    log("=" * 60)
    
    cards_result = await page.evaluate('''() => {
        // Find the grid
        const grids = Array.from(document.querySelectorAll('*')).filter(el => {
            const style = window.getComputedStyle(el);
            return style.display === 'grid' && el.children.length >= 1;
        });
        let targetGrid = grids.reduce((max, el) => el.children.length > (max ? max.children.length : 0) ? el : max, null);
        if (!targetGrid) return {error: "No grid found"};
        
        const cards = Array.from(targetGrid.children);
        return cards.slice(0, 8).map((card, idx) => {
            let cardHref = card.tagName.toLowerCase() === 'a' ? card.getAttribute('href') : null;
            if (!cardHref) {
                const aTag = card.querySelector('a[href*="/d/"], a[href*="/g/"]');
                if (aTag) cardHref = aTag.getAttribute('href');
            }
            
            const hasSpinner = !!card.querySelector('circle[stroke-dasharray], [class*="spin"], [class*="loading"], [class*="animate-spin"], svg animate, [role="progressbar"], canvas');
            const hasVideo = !!card.querySelector('video');
            const hasImg = !!card.querySelector('img');
            const hasSvg = !!card.querySelector('svg');
            const cardText = (card.innerText || '').substring(0, 80);
            
            // Check for canvas elements (usually used for loading animation)
            const canvasCount = card.querySelectorAll('canvas').length;
            const svgCount = card.querySelectorAll('svg').length;
            
            return {
                idx,
                tag: card.tagName,
                href: cardHref || '',
                hasSpinner,
                hasVideo,
                hasImg,
                hasSvg,
                canvasCount,
                svgCount,
                text: cardText,
                classes: (card.className || '').substring(0, 60),
            };
        });
    }''')
    
    if isinstance(cards_result, dict) and cards_result.get('error'):
        log(f"ERROR: {cards_result['error']}")
    else:
        log(f"\nFound {len(cards_result)} cards in grid:")
        for c in cards_result:
            status = "?"
            if c.get('hasSpinner'): status = "SPINNER"
            elif c.get('href') and ('/d/' in c['href'] or '/g/' in c['href']): status = "READY"
            else: status = "UNKNOWN"
            
            log(f"\n  Card #{c['idx']}:")
            log(f"    status: {status}")
            log(f"    tag: {c['tag']}")
            log(f"    href: {c['href'][:60] if c['href'] else 'NONE'}")
            log(f"    hasSpinner: {c['hasSpinner']}, hasVideo: {c['hasVideo']}, hasImg: {c['hasImg']}")
            log(f"    svgCount: {c['svgCount']}, canvasCount: {c['canvasCount']}")
            log(f"    text: '{c['text'][:60]}'")
    
    log("\n" + "=" * 60)
    log("TEST DONE!")
    log("=" * 60)
    
    try:
        await asyncio.sleep(30)
    except: pass
    
    await browser.close()
    await pw.stop()

if __name__ == "__main__":
    asyncio.run(main())

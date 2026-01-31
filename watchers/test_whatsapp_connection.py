"""Test WhatsApp Web connection - find correct selector."""
from playwright.sync_api import sync_playwright
import time

print('Opening WhatsApp Web...')
print()

with sync_playwright() as p:
    browser = p.chromium.launch_persistent_context(
        'D:/DigitalEmploy/watchers/whatsapp_session',
        headless=False,
        args=['--disable-blink-features=AutomationControlled']
    )

    page = browser.pages[0] if browser.pages else browser.new_page()
    page.goto('https://web.whatsapp.com', timeout=60000)

    print('Waiting 30 seconds for WhatsApp to load...')
    time.sleep(30)

    print()
    print('=== Testing different selectors ===')

    # Test various selectors
    selectors = [
        ('[data-testid="chat-list"]', 'chat-list'),
        ('#pane-side', 'pane-side'),
        ('[data-testid="default-user"]', 'default-user'),
        ('[aria-label="Search input textbox"]', 'search-box'),
        ('[data-testid="chatlist-header"]', 'chatlist-header'),
        ('[data-testid="menu-bar-menu"]', 'menu-bar'),
        ('div[role="application"]', 'application'),
        ('#app', 'app-div'),
        ('header', 'header'),
        ('aside', 'aside'),
    ]

    found = []
    for selector, name in selectors:
        try:
            elem = page.query_selector(selector)
            if elem:
                print(f'[FOUND] {name}: {selector}')
                found.append(selector)
            else:
                print(f'[  -  ] {name}: {selector}')
        except Exception as e:
            print(f'[ERROR] {name}: {e}')

    print()
    if found:
        print(f'Working selectors: {found}')
        print()
        print('Recommended selector for whatsapp_watcher.py:')
        print(f'  {found[0]}')
    else:
        print('No selectors found! WhatsApp UI may have changed significantly.')

    print()
    print('Closing browser in 5 seconds...')
    time.sleep(5)
    browser.close()
    print('Done!')

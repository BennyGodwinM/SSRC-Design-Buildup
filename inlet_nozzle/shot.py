import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1000, 'height': 900})
    pg.goto('file:///home/user/repo/inlet_nozzle/REPORT.html'); pg.wait_for_timeout(800); pg.screenshot(path='/tmp/rep1.png'); pg.screenshot(path='/tmp/rep_full.png', full_page=True)
    if len(sys.argv) > 1: pg.pdf(path=sys.argv[1], format='Letter', print_background=True, margin=dict(top='0.6in', bottom='0.6in', left='0.6in', right='0.6in'))
    b.close()

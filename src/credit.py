"""Make a tiny, transparent provenance label for clips using browser typesetting."""
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as a:
    browser=a.chromium.launch(channel='chrome')
    page=browser.new_page(viewport={'width':246,'height':23})
    page.set_content('<style>body{margin:0;background:transparent;color:white;text-align:center;font:600 12px/23px Arial,sans-serif}div{background:#0c1115ce;border-radius:4px}</style><div>Edited excerpt · ArmnetBench v0.1</div>')
    page.screenshot(omit_background=True,path=str(Path(__file__).with_name('credit.png')))
    browser.close()

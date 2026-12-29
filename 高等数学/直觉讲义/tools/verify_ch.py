# -*- coding: utf-8 -*-
# verify_ch.py — 动态断言：SIM 可交互、PQ 揭示、双视口控制台零错、深色对比
# 用法: python verify_ch.py <chapter.html>（需系统 Chrome + playwright）
import sys, json
from playwright.sync_api import sync_playwright

def verify(path):
    url = 'file:///' + path.replace('\\', '/')
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
        for tag, w, h in [('desktop', 1440, 900), ('mobile', 390, 844)]:
            page = browser.new_page(viewport={'width': w, 'height': h})
            errs = []
            page.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            page.on('pageerror', lambda e: errs.append(str(e)))
            page.goto(url)
            page.wait_for_load_state('networkidle')
            try:
                page.wait_for_selector('mjx-container', timeout=20000)
                page.wait_for_timeout(1500)
            except Exception:
                pass
            # SIM readout 点击前后必须变化
            sim = page.query_selector('[data-sim] .sim-step')
            if sim:
                before = page.evaluate("() => { const r = document.querySelector('.sim-readout'); return r ? r.textContent : ''; }")
                sim.click()
                page.wait_for_timeout(300)
                after = page.evaluate("() => { const r = document.querySelector('.sim-readout'); return r ? r.textContent : ''; }")
                results['sim_readout_changes'] = (before != after)
            else:
                results['sim_readout_changes'] = None  # no SIM in chapter
            # PQ 揭示可用
            pq = page.query_selector('.pq-card[data-truth] .pq-opts button')
            if pq:
                pq.click()
                page.wait_for_timeout(300)
                results['pq_reveal'] = page.evaluate("() => !!document.querySelector('.pq-card .pq-reveal:not([hidden])')")
            else:
                results['pq_reveal'] = None
            # MathJax 健康
            results[tag + '_mjx'] = page.evaluate("() => document.querySelectorAll('mjx-container').length")
            results[tag + '_merror'] = page.evaluate("() => document.querySelectorAll('merror,[data-mjx-error]').length")
            results[tag + '_console_errors'] = len(errs)
            # 横溢检查（移动端）
            if tag == 'mobile':
                results['mobile_overflow'] = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
            page.close()
        # 深色对比度抽查
        page = browser.new_page(viewport={'width': 1150, 'height': 900})
        page.goto(url)
        page.wait_for_timeout(1000)
        page.evaluate("() => document.documentElement.classList.add('aaa-dark')")
        page.wait_for_timeout(300)
        results['dark_body_bg'] = page.evaluate("() => getComputedStyle(document.body).backgroundColor")
        page.close()
        browser.close()
    ok = (results.get('sim_readout_changes') is not False and
          results.get('pq_reveal') is not False and
          results.get('desktop_merror', 0) == 0 and
          results.get('mobile_merror', 0) == 0 and
          results.get('desktop_console_errors', 1) == 0 and
          results.get('mobile_console_errors', 1) == 0 and
          results.get('mobile_overflow') is not True)
    print(json.dumps(results, ensure_ascii=False, indent=1))
    print('VERIFY', 'PASS' if ok else 'FAIL')
    return ok

if __name__ == '__main__':
    verify(sys.argv[1])

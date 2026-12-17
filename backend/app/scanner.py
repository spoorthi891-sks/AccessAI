import asyncio, ipaddress, socket
from pathlib import Path
from urllib.parse import urlparse
from playwright.async_api import async_playwright

async def validate_public_url(url: str) -> str:
    p = urlparse(url)
    if p.scheme not in ('http','https') or not p.hostname:
        raise ValueError('Only HTTP and HTTPS URLs are accepted.')
    host = p.hostname.lower()
    if host in ('localhost','localhost.localdomain') or host.endswith('.localhost'):
        raise ValueError('Localhost targets are not allowed.')
    loop = asyncio.get_running_loop()
    infos = await loop.run_in_executor(None, socket.getaddrinfo, host, p.port or (443 if p.scheme=='https' else 80))
    if not infos:
        raise ValueError('URL host could not be resolved.')
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
            raise ValueError('Private and internal network targets are not allowed.')
    return url

async def run_scan(url: str, max_pages: int = 5):
    await validate_public_url(url)
    results=[]
    pages=[]
    async with async_playwright() as pw:
        browser=await pw.chromium.launch(headless=True)
        context=await browser.new_context()
        queue=[url]
        visited=set()
        while queue and len(pages)<max_pages:
            page_url=queue.pop(0)
            if page_url in visited: continue
            visited.add(page_url)
            page=await context.new_page()
            try:
                response=await page.goto(page_url,wait_until='domcontentloaded',timeout=25000)
                final_url=page.url
                await validate_public_url(final_url)
                axe_path = Path(__file__).resolve().parents[2] / 'frontend' / 'node_modules' / 'axe-core' / 'axe.min.js'
                await page.add_script_tag(path=str(axe_path))
                audit=await page.evaluate('async () => await axe.run(document, {runOnly:{type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa","wcag22aa"]}})')
                pages.append(final_url)
                for violation in audit.get('violations',[]):
                    nodes=[]
                    for node in violation.get('nodes',[]):
                        nodes.append({'html':node.get('html',''),'target':node.get('target',[]),'failure_summary':node.get('failureSummary','')})
                    rule_id=violation.get('id','unknown')
                    category=('Images' if 'image' in rule_id else 'Colour Contrast' if 'contrast' in rule_id else 'Forms' if any(x in rule_id for x in ('label','input')) else 'Navigation' if any(x in rule_id for x in ('link','skip')) else 'ARIA' if 'aria' in rule_id else 'Headings' if 'heading' in rule_id else 'Keyboard Accessibility' if 'focus' in rule_id else 'General')
                    results.append({'rule_id':rule_id,'impact':violation.get('impact','moderate'),'category':category,'title':violation.get('help',''),'description':violation.get('description',''),'help_text':violation.get('help',''),'help_url':violation.get('helpUrl',''),'wcag_tags':violation.get('tags',[]),'page_url':final_url,'affected_count':len(nodes),'nodes':nodes})
                if len(pages)<max_pages:
                    links=await page.eval_on_selector_all('a[href]','els => els.map(e=>e.href).slice(0,30)')
                    origin=urlparse(url).netloc
                    for link in links:
                        if urlparse(link).netloc==origin and link not in visited and link not in queue:
                            queue.append(link)
            except Exception as exc:
                if isinstance(exc, ValueError): raise
            finally:
                await page.close()
        await browser.close()
    weights={'critical':25,'serious':12,'moderate':6,'minor':2}
    penalty=sum(weights.get(v['impact'],6)*v['affected_count'] for v in results)
    score=max(0,100-penalty)
    return {'score':round(score,1),'issues':results,'pages_scanned':len(pages)}

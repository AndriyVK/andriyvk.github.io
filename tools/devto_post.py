import json, re, sys, urllib.request
SITE = 'https://andriyvk.github.io'
TAGS = {
    'webpage-to-pdf-python': ['python', 'pdf', 'webdev', 'tutorial'],
    'heic-to-jpg-python-bulk': ['python', 'iphone', 'webdev', 'tutorial'],
    'word-to-pdf-python-without-word': ['python', 'pdf', 'automation', 'tutorial'],
    'crumpled-receipt-qr-code-ocr-python': ['python', 'ocr', 'qrcode', 'tutorial'],
    'wordpress-updates-reversible-rollback': ['wordpress', 'webdev', 'tutorial', 'devops'],
    'scanned-pdf-to-searchable-pdf-python': ['python', 'ocr', 'pdf', 'tutorial'],
    'bulk-whois-lookup-python': ['python', 'devops', 'webdev', 'tutorial'],
    'domain-and-ssl-expiry-check-python': ['python', 'devops', 'webdev', 'monitoring'],
    'scanned-price-list-to-csv': ['ocr', 'python', 'automation', 'tutorial'],
    'research-pdf-to-markdown-for-rag': ['rag', 'pdf', 'python', 'ai'],
    'ukrainian-scans-to-markdown': ['ocr', 'python', 'rag', 'ai'],
    'office-to-pdf-a-archive': ['pdf', 'python', 'tutorial', 'automation'],
    'ukrainian-text-to-speech-api': ['tts', 'python', 'api', 'ukrainian'],
    'tiktok-video-frames-for-ai': ['ai', 'tiktok', 'python', 'n8n'],
    'docx-to-mp3-ukrainian-voice-subtitles': ['tts', 'python', 'automation', 'tutorial'],
    'youtube-subtitles-in-ukrainian': ['youtube', 'python', 'api', 'ai'],
    'mcp-document-tools-for-ai-agents': ['mcp', 'ai', 'python', 'tutorial'],
    'ukrainian-documents-to-markdown-5-actors-compared': ['ocr', 'pdf', 'rag', 'python'],
    'ocr-cyrillic-images-5-actors-compared': ['ocr', 'python', 'ai', 'tutorial'],
    'google-news-monitoring-ukrainian-russian': ['news', 'python', 'ai', 'tutorial'],
    'translate-videos-ukrainian-subtitles-api': ['video', 'ai', 'python', 'tutorial'],
    'extract-frames-from-video-api': ['video', 'python', 'ai', 'tutorial'],
    'google-news-scrapers-compared': ['news', 'python', 'webscraping', 'ai'],
    'transcribe-audio-podcasts-api': ['ai', 'python', 'podcast', 'tutorial'],
    'video-frames-thumbnails-ai-n8n-compared': ['video', 'ai', 'n8n', 'python'],
}
# dev.to-specific titles (differ from the blog on purpose)
TITLES = {
    'office-to-pdf-a-archive': 'Convert DOCX, XLSX and PPTX to PDF/A in bulk with Python (fonts embedded, Cyrillic OK)',
}
def unwrap(text):
    """dev.to shows every line break of the source; join the wrapped lines of paragraphs, list items and quotes."""
    out, code = [], False
    for line in text.split('\n'):
        if line.startswith('```'):
            code = not code
            out.append(line)
            continue
        prev = out[-1] if out else ''
        block = re.match(r'(#{1,6} |\||[-*] |\d+\. |!\[|---|<|```)', line.lstrip())
        plain_prev = prev.strip() and not re.match(r'(#{1,6} |\||---|<|```|!\[)', prev.lstrip())
        if code or not line.strip() or not plain_prev or prev.endswith('  '):
            out.append(line)
        elif line.startswith('> ') and prev.startswith('> '):
            out[-1] = prev + ' ' + line[2:].strip()
        elif block or line.startswith('>') or prev.startswith('>'):
            out.append(line)
        else:
            out[-1] = prev + ' ' + line.strip()
    return '\n'.join(out)
def load(slug):
    head, body = open(f'/home/user/andriyvk.github.io/src/posts/{slug}.md', encoding='utf-8').read().split('\n---\n', 1)
    meta = dict(l.split(': ', 1) for l in head.splitlines() if ': ' in l)
    body = re.sub(r'<audio[^>]*src="([^"]+)"[^>]*></audio>', lambda m: f'[▶ Listen to the MP3 sample]({SITE}{m.group(1)})', body)
    body = re.sub(r'\]\((/[^)]*)\)', lambda m: f']({SITE}{m.group(1)})', body)
    # dev.to opens links with rel=noreferrer, so the source of a click is visible through utm_source only
    body = re.sub(r'\]\((https://(?:apify\.com|ladomsoft\.com\.ua|wordpress\.org/plugins)/[^)?#]*)\)', r'](\1?utm_source=devto)', body)
    body = unwrap(body)
    body += f'\n\n---\n*Originally published at [{SITE.split("//")[1]}]({SITE}/{slug}/).*\n'
    return meta, body
def call(method, path, data=None):
    req = urllib.request.Request('https://dev.to/api' + path, method=method,
        data=json.dumps(data).encode() if data is not None else None,
        headers={'accept': 'application/vnd.forem.api-v1+json', 'api-key': 'proxy-injected',
                 'Content-Type': 'application/json', 'User-Agent': 'andriyvk-blog-crosspost'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)
if __name__ == '__main__':
    slug, published = sys.argv[1], sys.argv[2] == 'publish'
    meta, body = load(slug)
    art = {'title': TITLES.get(slug, meta['title']), 'body_markdown': body, 'published': published, 'tags': TAGS[slug],
           'canonical_url': f'{SITE}/{slug}/', 'description': meta['description'] if len(meta['description']) <= 250 else meta['description'][:247].rsplit(' ', 1)[0] + '...'}
    if len(sys.argv) > 3:
        r = call('PUT', f'/articles/{sys.argv[3]}', {'article': art})
    else:
        r = call('POST', '/articles', {'article': art})
    print(r['id'], r.get('published'), r.get('url'), r.get('canonical_url'))

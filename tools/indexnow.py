"""Tell IndexNow (Bing and others) about blog pages. The key is public by design: <key>.txt in the site root.
Usage: python3 tools/indexnow.py [/path/ ...]   (no arguments = every page in sitemap.xml)"""
import glob, json, os, re, sys, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = 'andriyvk.github.io'
key = next(n for n in map(os.path.basename, glob.glob(ROOT + '/*.txt')) if re.fullmatch(r'[0-9a-f]{32}\.txt', n))[:-4]
urls = [f'https://{HOST}{p}' for p in sys.argv[1:]] or re.findall(r'<loc>([^<]+)', open(ROOT + '/sitemap.xml').read())
req = urllib.request.Request('https://api.indexnow.org/indexnow', method='POST',
    data=json.dumps({'host': HOST, 'key': key, 'keyLocation': f'https://{HOST}/{key}.txt', 'urlList': urls}).encode(),
    headers={'Content-Type': 'application/json; charset=utf-8', 'User-Agent': 'blog-indexnow'})
print(len(urls), 'urls, HTTP', urllib.request.urlopen(req, timeout=30).status)

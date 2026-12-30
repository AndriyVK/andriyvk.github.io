title: Webpage to PDF in Python: a list of URLs into clean PDFs and one file with bookmarks
description: Save web pages as PDF from a script, without a browser on your machine. No cookie window on every sheet, no cut lines of code, and a check that nothing is missing.
date: 2026-12-30
lang: en
slug: webpage-to-pdf-python
---
Documentation for a trip, a contract page for the archive, twenty articles for one reader: the list of links is ready, and each of
them has to become a PDF. By hand it is Ctrl+P for every tab. Here is a script that takes the whole list, returns a PDF for each page
and one file with bookmarks, and then checks that no section is missing.

I compared it with plain browser printing on 39 real pages. **With the tool every page was whole: no cut lines of code, and no cookie
window on every sheet.** Plain printing cut code on 7 of them and printed a window or a bar over every sheet on 9.

> Disclosure: I built the tool used here, [Website Screenshot & PDF](https://apify.com/ai_admin/website-screenshot) on Apify. Its source
> code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

![The same two pages, saved with the tool and with plain browser printing: the cookie window covers the text, and a line of code is cut](/assets/img/webpage-to-pdf-clean-and-plain.png)

*The same pages on the same day. On the right a cookie window covers the list, and the line with `"toy.heic"` is cut at the edge.*

## The script

```python
import html, io, re, urllib.request
from apify_client import ApifyClient
from pypdf import PdfReader

PAGES = [
    "https://docs.python.org/3/library/asyncio-task.html",
    "https://nginx.org/en/docs/beginners_guide.html",
    "https://andriyvk.github.io/heic-to-jpg-python-bulk/",
]
client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/website-screenshot").call(run_input={
    "urls": [{"url": url} for url in PAGES],
    "format": "pdf",
    "pdfPageNumbers": True,   # "2 / 7" at the bottom
    "mergePdf": True,         # also one file with a bookmark for each page, free
})
items = list(client.dataset(run.default_dataset_id).iterate_items())
for item in items:
    print(item["key"], item.get("status", ""), item.get("pages", ""), item.get("warnings", ""))
```

Install the library with `pip install apify-client pypdf`. Nothing else is needed: no browser and no driver on your machine. Your token is in
the Apify Console, in the settings, under API & Integrations. The output
of a real run:

```text
0001-docs.python.org-3-library-asyncio-task.html.pdf 200
0002-nginx.org-en-docs-beginners-guide.html.pdf 200
0003-andriyvk.github.io-heic-to-jpg-python-bulk.pdf 200
merged.pdf  39
```

`merged.pdf` has all 39 sheets in the order of the list and a bookmark with the title of each page. The links inside still work, and
the text can be searched and copied.

## Is anything missing?

You do not have to leaf through 39 sheets to be sure. The second part takes the headings of each page and looks for them in its PDF:

```python
def load(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(request).read()

def letters(text):
    return re.sub(r"\W+", "", text).lower()

for item in items:
    if item.get("merged"):
        continue
    page = load(item["url"]).decode()
    headings = [html.unescape(re.sub(r"<[^>]+>", "", h)) for h in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", page, re.S)]
    pdf = PdfReader(io.BytesIO(load(item["fileUrl"])))
    text = letters(" ".join(sheet.extract_text() for sheet in pdf.pages))
    lost = [h.strip() for h in headings if letters(h) not in text]
    print(item["title"][:40], "- sheets:", len(pdf.pages), "headings:", len(headings), "lost:", lost)
```

```text
Coroutines and tasks - Python 3.15.3 doc - sheets: 26 headings: 16 lost: []
Beginner's Guide - sheets: 8 headings: 2 lost: []
Convert HEIC to JPG in Python in bulk: t - sheets: 5 headings: 8 lost: []
```

An empty list means that every section is there.

## 39 real pages

I took 39 pages, documentation, articles and references, from MDN and GitHub to NASA and the NHS, and printed each one twice: with this
tool and with the browser itself, on the same paper with the same margins. Then I looked for the words of
every page in both PDFs, and on 28 pages also for each of 2,208 paragraphs, table cells and blocks of code.

| Check | This tool | Plain printing |
|---|---|---|
| Pages with lines of code cut at the edge | **0** | 7 |
| Pages with a window or a bar over every sheet | **0** | 9 |
| Pages that stop before their end | **0** | 1 |

What makes the difference:

- **Floating blocks are printed once or not at all.** A browser repeats a chat button or a cookie window on every sheet. Here the bar at the
  top stays where the page has it, and the rest is left out.
- **Long lines are wrapped.** On the screen you scroll them sideways, on paper there is nowhere to scroll.
- **The page is printed to its end,** also when a site locks it to the height of the window and scrolls inside.
- **Pictures are there,** because the page is scrolled to the end before it is saved.
- **A block page is named.** When a site answers "Just a moment..." or an error, `warnings` says so, so an empty sheet does not get into your archive.

## What else it takes

- **Paper:** A4, Letter, Legal, A3 or A5, portrait or landscape, your own margins.
- **Your own HTML:** put an invoice or a report into `html`, and it is printed exactly as you wrote it.
- **As on the screen:** `"pdfScreenMedia": True` keeps the colours and menus of the site instead of its print style.
- **Pictures instead of PDF:** set `format` to `png`, `jpeg` or `webp`, on a desktop, a tablet or a phone.

Need to keep Word files next to the pages? See
[Convert Word to PDF in Python without Word](/word-to-pdf-python-without-word/).

## Price

One page costs $0.005 on Apify's free plan and from $0.004 on paid ones, whatever the number of sheets, plus $0.005 for a run. The three
pages above cost $0.02 on the free plan, and the merged PDF is free. A page that does not load is free too. A fair price, with no hidden extras.

## Try it in two minutes

No code needed for the first try:

1. Open [Website Screenshot & PDF](https://apify.com/ai_admin/website-screenshot) and press **Try for free**.
2. Put in your links and choose **pdf** as the format.
3. Press **Start** and open the link in `fileUrl`. Apify's free plan includes $5 of usage every month.

Which page would you like to see as a clean PDF? Leave the link in the comments, and I will show the result.

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Website Screenshot & PDF](https://ladomsoft.com.ua/product/apify-website-screenshot/) has a page there, in Ukrainian.

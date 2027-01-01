title: Convert Word to PDF in Python without Word: DOCX, DOC and ODT in one run, every word checked
description: A script turns Word files into PDF on any system, no Word needed. Then it checks that no word was lost and none was added. Tested on 102 real Word files.
date: 2026-12-29
lang: en
slug: word-to-pdf-python-without-word
---
Python libraries that call Word need Word on the same computer, so they do not run on a Linux server or in a container.
Here is a script that converts DOCX, old DOC and ODT files from links, on any system, and then checks the result: is every
word still there, and was nothing added?

I ran the same check on 102 real Word files: **all 102 were converted, and 279,472 of 279,474 words were found in the PDFs**.

> Disclosure: I built the tool used here, [Office to PDF](https://apify.com/ai_admin/office-to-pdf) on Apify. Its source
> code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The script

```python
from apify_client import ApifyClient

BASE = "https://andriyvk.github.io/assets/files/"
FILES = ["quotation.docx", "agreement.doc", "notes.odt"]
client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/office-to-pdf").call(run_input={
    "sources": [{"url": BASE + name} for name in FILES],
    "mergeIntoOne": True,   # also one PDF with all documents, free
})
items = list(client.dataset(run.default_dataset_id).iterate_items())
for item in items:
    print(item.get("fileName", "merged"), item["pages"])   # the file is in item["pdfUrl"]
```

Install the library with `pip install apify-client pypdf`. The samples are mine, with an invented company, so the script runs as is:

```text
quotation.docx 1
agreement.doc 1
notes.odt 1
merged 3
```

![Three PDF pages: a quotation with a table, an agreement in Ukrainian and meeting notes](/assets/img/word-to-pdf-three-files.png)

Tables, lists, headers and footers stay in place, and Ukrainian text stays text you can search and copy.

## Is every word and number still there?

A converted file can look fine and still miss a row of a table. So compare the words and the numbers, and count them: a name that
stood twice must stand twice. This part reads the DOCX and the PDF and prints two lists, what was lost and what was added:

```python
import html, io, re, unicodedata, urllib.request, zipfile
from collections import Counter
from pypdf import PdfReader

def right_to_left(char):   # Arabic, Persian, Urdu, Hebrew
    return unicodedata.bidirectional(char) in ("R", "AL")

def tokens(text):
    letters = [c for c in unicodedata.normalize("NFKC", text) if right_to_left(c) and c.isalpha() and c != "\u0640"]
    text = "".join(" " if right_to_left(c) else c for c in text)
    words = re.findall(r"[^\W\d_]{3,}", text.lower())
    numbers = re.findall(r"\d+(?:[.,:/-]\d+)*", text)   # 121.50 and 29.12.2026 stay whole
    return Counter(words + numbers + letters)

def load(url):
    return io.BytesIO(urllib.request.urlopen(url).read())

docx = zipfile.ZipFile(load(BASE + FILES[0]))
source = ""
for name in docx.namelist():
    if re.match(r"word/(document|header|footer|footnotes|endnotes)\d*\.xml", name):
        xml = re.sub(r"</w:p>|<w:(br|tab)\b[^>]*>", " ", docx.read(name).decode())
        xml = re.sub(r"(?s)<mc:Fallback>.*?</mc:Fallback>|<w:instrText.*?</w:instrText>", "", xml)   # not printed
        source += html.unescape(re.sub(r"<[^>]+>", "", xml)) + " "

pdf = PdfReader(load(items[0]["pdfUrl"]))
result = " ".join(page.extract_text() for page in pdf.pages)

print("lost:", dict(tokens(source) - tokens(result)))
print("added:", dict(tokens(result) - tokens(source)))
```

```text
lost: {}
added: {}
```

Both are empty. Change one price in the PDF from 24.50 to 245.0, and the check answers `lost: {'24.50': 1}` and `added: {'245.0': 1}`.
Counting and numbers are here thanks to a reader: my first version compared words only, each of them once.

## 102 real Word files

Samples are easy, so I took 102 files that people had written in Word and shared on archive.org: reports, tenders, books,
minutes, from 2 to 57 pages.

| Check | Result |
|---|---|
| Files converted | **102 of 102** |
| Words found in the PDF | **279,472 of 279,474** |
| Numbers found in the PDF | **14,463 of 14,473** |
| Same number of pages as in Word, give or take one | **94 of 102** |
| Table cells in the right order, pairs of neighbours checked | **864 of 864** |
| PDF/A-2b, checked with the open tool veraPDF | **102 of 102** |

Words split between two lines were joined before counting. The two missing words are Arabic: they are on the page, only the first
version of my script read their letters in another form. Of the ten numbers, seven are one field that a file keeps with two different values: the tool
prints the one the DOCX standard asks for and names both in `warnings`. The other three are parts of one web address that is longer
than the sheet is wide.

**The check paid off:** in one report the rows of a table came out empty, because their height was fixed and smaller than the cell margins. The tool now frees such rows by itself, and the table
is whole.

**Arabic, Persian, Urdu and Hebrew are counted by letter.** `pypdf` hands many of these words back in reverse, and vowel marks cut
them into pieces, so a count of words reports losses that never happened: in 19 Word files with such text it called 22,993 of 26,855
words lost. `unicodedata.normalize("NFKC", text)` alone, the usual advice, does not help. Letters do not depend on the direction:
**153,064 of 153,074 found, and in 17 of the 19 files every single one**. The ten are traced: seven are a word the author typed
in place of the line above the footnotes, which the tool names in `warnings`, and three are on the page, only `pypdf` reads them in
another form. Take one word out of the source, and its letters show up in
`added`. A header is printed on every page, so its letters show up there too. The count does not see the order of the letters, so
open one such page as well. When a file has marks of the Quran, the tool
prints its Arabic text in one font, so the marks stay in their places.

**Could two cells trade places?** A reader asked, and counting words would not show it. So I compared the places on the page
too: cells of a row must go from left to right as in Word, and rows from top to bottom. In the tables of these files, and in a test
file with its own marker in each of its cells, no cell had moved. A copy with two cells swapped on purpose was caught.

Page breaks stay close because Calibri and Cambria are replaced by fonts with the same letter widths, and Aptos, Segoe UI, Verdana and
other Office fonts by the closest free ones.

## What else it takes

- **Old and open formats:** DOC, RTF, ODT and TXT, not only DOCX. Excel and PowerPoint files go into the same list.
- **Share links as they are:** Google Drive, Google Docs and Dropbox links from the "Copy link" button.
- **PDF/A for archives:** add `"pdfA": True`. More about it in
  [Word, Excel and PowerPoint to PDF/A](/office-to-pdf-a-archive/).
- **No surprise in the bill:** a file that cannot be opened gets an `error` field and is free.

Web pages for the same folder? See [Webpage to PDF in Python](/webpage-to-pdf-python/): a list of links into clean PDFs.

## Price

One document costs $0.01 on Apify's free plan and from $0.008 on paid ones, whatever the number of pages, plus $0.002 for a
run. The three files above cost $0.032 on the free plan, and the merged PDF is free. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [Office to PDF](https://apify.com/ai_admin/office-to-pdf) and press **Try for free**.
2. The input is already filled with a working example: press **Start**, or put in links to your own files.
3. Open the link in `pdfUrl`. Apify's free plan includes $5 of usage every month.

Which document always breaks when you convert it?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Office to PDF & PDF/A](https://ladomsoft.com.ua/product/apify-office-to-pdf/) has a page there, and there is [a short guide to a folder of Word files](https://ladomsoft.com.ua/dohovory-z-word-u-pdf-pachkoiu/), both in Ukrainian.

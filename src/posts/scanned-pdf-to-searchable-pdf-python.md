title: Make a scanned PDF searchable with Python: OCR, sideways pages and Ctrl+F
description: In a 1966 NASA scan the search finds a word 0 times. After one Python script it finds all 21 mentions, sideways pages included. Code, check and price.
date: 2026-12-28
lang: en
slug: scanned-pdf-to-searchable-pdf-python
---
A scanned PDF is a set of photos: Ctrl+F finds nothing, and you cannot copy a line. A searchable PDF looks the same but
has the recognized text under each page. Here is a script that makes one from a link, turns sideways pages upright,
replaces a bad old text layer and then checks that the words are really there.

> Disclosure: I built the tool used here, [Image to Text OCR](https://apify.com/ai_admin/image-to-text-ocr) on Apify. Its
> source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The scan

The example is six pages of
[Chronological Listing of Lunar Events](https://ntrs.nasa.gov/citations/19660015638) (B. M. Middlehurst and
J. M. Burley, 1966), a public report from the NASA archive. It is a good test: a typewriter, dust on the glass, and a
wide table that was scanned sideways on five pages out of six.

The file was recognized once before, like many old archives, so it already has a text layer. The search in it is still
of little use: the word Aristarchus is printed 21 times on these pages, and Ctrl+F finds it 0 times.

## The script

```python
import urllib.request
from apify_client import ApifyClient
from pypdf import PdfReader

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/image-to-text-ocr").call(run_input={
    "sources": [{"url": "https://ntrs.nasa.gov/api/citations/19660015638/downloads/19660015638.pdf"}],
    "pages": "3-8",
    "languages": ["eng"],
    "autoRotate": True,        # turn sideways pages upright
    "searchablePdf": True,     # save a PDF with a text layer
    "replaceTextLayer": True,  # drop the old, badly recognized layer
})
pages = list(client.dataset(run.default_dataset_id).iterate_items())
urllib.request.urlretrieve(pages[0]["pdfUrl"], "searchable.pdf")

for number, page in enumerate(PdfReader("searchable.pdf").pages, 1):
    text = page.extract_text()
    print(number, text.count("Aristarchus"), text.count("Copernicus"))
```

Install the two libraries with `pip install apify-client pypdf`. The run took about a minute.

## Does the search really work?

I picked a word that is easy to count by eye: Aristarchus, the crater where observers kept seeing lights. The script
printed how many times the word is found on each page. The second number is a control: Copernicus is a crater too, but
this name is not printed on these pages.

```text
1 0 0
2 0 0
3 5 0
4 4 0
5 4 0
6 8 0
```

Then I counted it in the scan itself: 5, 4, 4 and 8 on the same pages. **All 21 mentions are found**, each in its
place on the page. This is page 6 of the finished PDF, with the found words marked:

![Page 6 of the searchable PDF: all eight mentions of Aristarchus are found in their places](/assets/img/searchable-pdf-found-words.jpg)

Both columns matter. The exact counts show that every page was read and no word was doubled; the zeros show that the
absent name was not made up. I test this on photos without text, noise and patterns as well: they gave no words at all. Keep both checks for your own archive: one name you know and one that must be absent,
counted page by page. A reader suggested the second one, thank you.

## What happens to the pages

- **Sideways pages are turned upright.** With `autoRotate` the five table pages came back readable, and `rotated` in the
  result says by how many degrees each one was turned: here 90. I also took ten table pages, five from this scan and five
  clean ones, and turned each to all four sides: **40 of 40 came back upright**.
- **Faded lines get a second reading.** Pale text below a clear paragraph is found, read with its own contrast and put in its
  place. Numbers from such lines that are not certain are listed in `warnings`, so you know which ones to
  check.
- **The look stays the same.** The page image is kept, and the text is added as an invisible layer over it.
- **The file stays small.** The six pages were 189 KB before and 319 KB after.
- **The old layer is replaced on scans.** `replaceTextLayer` swaps an invisible layer for the new one. Pages with real,
  visible text stay as they are, so a file that is half scan and half export from Word can go in whole.

## The text comes along

The same run returns the text of every page with `meanConfidence` from 0 to 100. In this scan it is 88-94. Sort your
archive by this number, and the pages that deserve a look come first. A table is returned as rows of cells in `tables`.

## Check every page in CI

The tool can judge each page itself. Give it the lowest confidence you accept, the words you know and a word that must
not be there. Here is a complete script for GitHub Actions, GitLab CI or any other runner:

```python
import sys
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/image-to-text-ocr").call(run_input={
    "sources": [{"url": "https://ntrs.nasa.gov/api/citations/19660015638/downloads/19660015638.pdf"}],
    "pages": "3-8",
    "languages": ["eng"],
    "autoRotate": True,
    "minConfidence": 80,
    "expectedWords": [
        {"word": "Aristarchus", "page": 5, "count": 5},
        {"word": "Aristarchus", "page": 6, "count": 4},
        {"word": "Aristarchus", "page": 7, "count": 4},
        {"word": "Aristarchus", "page": 8, "count": 8},
    ],
    "absentWords": ["Copernicus"],
    "failOnProblems": True,    # the run itself ends as FAILED
})
report = client.key_value_store(run.default_key_value_store_id).get_record("REPORT")["value"]
print("passed:", report["passed"], "- pages ok:", report["ok"], "of", report["pages"])
for p in report["problems"]:
    print(p["page"], p["status"], p.get("word", ""), p.get("found", p.get("confidence")))
sys.exit(0 if report["passed"] else 1)
```

The six pages pass, and the exit code is 0:

```text
passed: True - pages ok: 6 of 6
```

To see the check work, I switched `autoRotate` off, so the sideways pages were read lying on their side. The run ended as
`FAILED`, the exit code was 1, and the report names every page:

```text
passed: False - pages ok: 1 of 6
4 low_confidence  30.6
5 low_confidence  47.9
6 low_confidence  45.6
7 low_confidence  40.1
8 low_confidence  38.8
5 word_count Aristarchus 0
6 word_count Aristarchus 0
7 word_count Aristarchus 0
8 word_count Aristarchus 0
```

All results stay saved after a failed check, so you can open the pages and look.

Each page in the result has the same mark in `status`:

- `ok` - text was read, and its confidence is not below your limit;
- `blank` - an empty sheet, which is not a problem;
- `low_confidence` - the text is there, but look at it;
- `unread` - something is on the page, but no text came out.

So an empty sheet and a page that was not read never look the same. Word counts are exact: a missed word and a doubled
one both stop the build. When the right number may vary, give a range instead of `count`: `{"word": "Total", "min": 3, "max": 5}`, or
only one of the two.

## Other files and languages

`sources` takes several links at once: PDF, JPG, PNG, TIFF, HEIC, and share links from Google Drive and Dropbox. Photos
of pages become a PDF too. `languages` takes one or several of 38 languages, for example `["ukr", "eng"]`.

Download the finished file in the same script, as above: on Apify's free plan the results of a run are stored for 7 days.

## Price

One page costs $0.005 on Apify's free plan and from $0.004 on paid ones, and the searchable PDF is included. These six
pages cost $0.031 on the free plan together with the start of the run. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [Image to Text OCR](https://apify.com/ai_admin/image-to-text-ocr) and press **Try for free**.
2. Put a link to your scan into **Image or PDF URLs** and switch on **Searchable PDF**. Switch on **Auto-rotate** for sideways pages and **Replace old text layer** for old archives.
3. Press **Start** and open the link in `pdfUrl`. Apify's free plan includes $5 of usage every month.

Which paper archive would you search first if Ctrl+F worked in it?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Image to Text OCR](https://ladomsoft.com.ua/product/apify-image-to-text-ocr/) has a page there, in Ukrainian.

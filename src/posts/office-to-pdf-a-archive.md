title: Word, Excel and PowerPoint to PDF/A by API - for archives and e-filing
description: Convert DOCX, XLSX and PPTX (Cyrillic included) to PDF/A-2b in bulk with one API call - a real run, what I checked in the output, and the price.
date: 2026-11-07
lang: en
slug: office-to-pdf-a-archive
pair: office-v-pdf-a-sud-arkhiv
---
Archives, document management systems and some e-filing portals accept only PDF/A: a PDF with every font embedded
and nothing that depends on the viewer's computer. When there is a whole folder of them,
contracts, tables and slides, [Office to PDF](https://apify.com/ai_admin/office-to-pdf) converts it in one call. Every output below is from a real run on 7 November 2026.

> Disclosure: I built the tool used here, [Office to PDF Converter](https://apify.com/ai_admin/office-to-pdf) on Apify.
> It runs LibreOffice in a container. The source code is open:
> [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## One call, several files

```bash
pip install apify-client
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/office-to-pdf").call(run_input={
    "sources": [
        {"url": "https://api.apify.com/v2/key-value-stores/FloomuI2DrQCJazY8/records/doc-uk.docx"},
        {"url": "https://api.apify.com/v2/key-value-stores/FloomuI2DrQCJazY8/records/sheet-uk.xlsx"},
    ],
    "pdfA": True,          # PDF/A-2b instead of a plain PDF
    "mergeIntoOne": True,  # also one merged.pdf in input order (free)
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item.get("fileName", "merged"), item["pages"], "pages", item["pdfUrl"])
```

The two sample files are public, so the code runs as is. Formats: DOCX, DOC, ODT, RTF, TXT, HTML, XLSX, XLS, ODS,
CSV, PPTX, PPT, ODP and images.

## The real output

```text
doc-uk.docx    1 page   44,040 bytes  pdfA: true
sheet-uk.xlsx  2 pages  32,574 bytes  pdfA: true
merged.pdf     3 pages  34,927 bytes  documents: 2
```

## What I checked in the PDF

A file that says «PDF/A» is not always one, so I opened the Word result:

- **The PDF/A label is there:** the XMP metadata says `pdfaid:part 2`, `pdfaid:conformance B` - PDF/A-2b.
- **An independent checker agrees:** I converted 102 real Word files with `pdfA` and ran them through [veraPDF](https://verapdf.org/),
  the open tool made for this check. All 102 passed as PDF/A-2b.
- **All fonts are embedded** (`pdffonts`: `emb yes` for every font). This is what PDF/A is about: the file looks the
  same on any computer, in ten years too.
- **The Cyrillic text is real text,** not a picture: `pdftotext` gives back «Звіт про постачання», «Склад у Львові
  отримав 1240 палет…» - so the archive's search finds it.
- **Lines and pages stay in place.** Instead of Calibri and Cambria, which are Microsoft fonts, the file carries Carlito and
  Caladea, free fonts with the same letter widths: the text breaks in the same places, only the letter shapes differ a little.

Start with one file of your own: Apify's free plan is enough for that. Look at the PDF, show it to your archive or portal, and
then convert the whole folder.

## Price

**$10 per 1,000 documents on Apify's free plan, from $8 on paid ones**, whatever the number of pages; merging is free; a file that fails to convert is not
charged; each run adds $0.002. The run above cost 2.2 cents on the free plan. A fair price, with no hidden extras.

Need plain PDF from a folder of Word files? See
[Convert Word to PDF in Python without Word](/word-to-pdf-python-without-word/): the same tool, checked by words and numbers on 102 files.

## For court and archive files

PDF/A is about how a file is stored. If a court or an agency also asks for a qualified electronic signature, sign the
finished PDF/A with your own signing tool.

## From an AI agent

The converter is also an MCP tool: `https://mcp.apify.com?tools=ai_admin/office-to-pdf`, so Claude, Cursor or any MCP
client can turn the files it has prepared into PDF/A.

## Try it in two minutes

1. Open [Office to PDF Converter](https://apify.com/ai_admin/office-to-pdf) and press **Try for free**.
2. The input is already filled with a working example: press **Start**, or put in links to your own files.
3. Apify's free plan includes $5 of usage every month - enough to test it on your own data.

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Office to PDF & PDF/A](https://ladomsoft.com.ua/product/apify-office-to-pdf/) has a page there, in Ukrainian.

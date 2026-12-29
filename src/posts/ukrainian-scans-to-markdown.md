title: Ukrainian scanned PDFs to Markdown for RAG and LLMs
description: How to turn scanned Ukrainian (Cyrillic) PDFs, Word and Excel files into clean Markdown and chunks for an AI pipeline - with a real run, its output and the price.
date: 2026-11-06
lang: en
slug: ukrainian-scans-to-markdown
pair: skany-ukrainskoyu-v-markdown
---
Most document-to-text tools are tuned for English. A scanned Ukrainian invoice or court decision often comes back
as Latin look-alike gibberish, or with its tables lost. This guide shows a pipeline that keeps Cyrillic text,
headings and tables - every output below is from a real run on 24 December 2026.

> Disclosure: I built the tool used here, [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown)
> on Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## What you get

One record per document: the Markdown, every table as rows of cells, optional chunks with their nearest heading
(ready for a vector database), and page counts. PDF pages with a text layer are read directly; scanned pages and
images go through Tesseract OCR, which has a proper Ukrainian model.

Formats: PDF, scanned PDF, PNG/JPG/TIFF, DOCX/DOC, XLSX/XLS, PPTX/PPT, ODT/ODS/ODP, RTF, HTML.

## Run it from Python

```bash
pip install apify-client
```

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [
        {"url": "https://api.apify.com/v2/key-value-stores/FloomuI2DrQCJazY8/records/scan-uk.pdf"},
        {"url": "https://api.apify.com/v2/key-value-stores/FloomuI2DrQCJazY8/records/sheet-uk.xlsx"},
    ],
    "ocrMode": "auto",          # OCR only pages without a text layer
    "ocrLanguages": ["ukr", "eng"],  # the languages in the scan
    "includeTables": True,
    "chunkSize": 800,           # characters per chunk, 0 = no chunks
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["fileName"], item["ocrPages"], "OCR pages")
    print(item["markdown"])
```

The two sample files are public, so you can run this as is. Your own files work by URL, or from your Apify
key-value store.

## The real output

**A one-page scan** (`scan-uk.pdf`, no text layer - 1 OCR page):

```text
Звіт про постачання

Склад у Львові отримав 1240 палет будівельних матеріалів протягом третього кварталу. Терміни доставки скоротилися на дванадцять відсотків після запровадження нового графіка.

| Товар | Кількість | Ціна |
| --- | --- | --- |
| Цемент | 420 | 96,50 |
| Арматура | 180 | 412,00 |
```

The text is right, letter for letter, and the ruled table is a real table - in the Markdown and as JSON rows
`[["Товар", "Кількість", "Ціна"], ["Цемент", "420", "96,50"], ["Арматура", "180", "412,00"]]`.

**The same content as an Excel file** (`sheet-uk.xlsx`, 0.2 s) - here the structure is exact:

```text
## Data

| Товар | Кількість | Ціна |
| --- | --- | --- |
| Цемент | 420 | 96,50 |
| Арматура | 180 | 412,00 |
| Total | 600 | 1,234.50 |
```

Cell values are kept as written: `96,50` stays `96,50`, it is not turned into a float.

**Numbers you can add up.** Switch on `parseNumbers`, and `numbers` gives a value next to the original text, without changing it.
Here are three cells from two tables:

```json
{"text": "96,50", "value": 96.5, "format": "1.234,56", "decidedBy": "cell"}
{"text": "1.234", "value": 1234, "format": "1.234,56", "decidedBy": "column"}
{"text": "1,234", "value": null, "ambiguous": true, "candidates": [1234, 1.234]}
```

The first number tells its format itself. For the second one the other prices in the column decided. In the third table nothing
tells whether 1,234 is a thousand or a bit over one, so **the tool does not guess**: it gives both readings and leaves the choice to
you. A reader suggested it, thank you.

## One setting that matters: OCR languages

Many Cyrillic letters look exactly like Latin ones. With `"ocrLanguages": ["ukr", "eng"]` the tool checks such words
against Tesseract's Ukrainian dictionary, so «Арматура» stays Cyrillic, while `Excel`, `API` or `copy` stay as they are.
For the cleanest text, list the languages that are really on the page.

## Price

You pay per page: **$1.50-2 per 1,000 text pages on paid plans ($2.50 on the free plan) and $4 per 1,000 OCR pages**
(Apify pay-per-event pricing; OCR is
charged only for pages that needed it). A document that cannot be downloaded or read is not charged. The two files
above cost a fraction of a cent.

## For the best result

- **Have the original Word or Excel file?** Convert it directly: its tables come over cell by cell.
- **Scans:** 300 dpi printed pages with ruled tables give the cleanest text and tables.
- **Photos of documents:** the [Image to Text OCR](https://apify.com/ai_admin/image-to-text-ocr) Actor auto-rotates
  pages and returns a confidence for every word.

## Use it from an AI agent

The same tool is available through the Apify MCP server, so Claude, Cursor or any MCP client can call it:
`https://mcp.apify.com?tools=ai_admin/document-to-markdown`. A local MCP server with all our tools is in
[the GitHub repository](https://github.com/AndriyVK/-apify-document-tools/tree/main/mcp-server).

## Try it in two minutes

1. Open [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown) and press **Try for free**.
2. The input is already filled with a working example: press **Start**, or put in links to your own files.
3. Apify's free plan includes $5 of usage every month - enough to test it on your own data.

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Document to Markdown for AI](https://ladomsoft.com.ua/product/apify-document-to-markdown/) has a page there, in Ukrainian.

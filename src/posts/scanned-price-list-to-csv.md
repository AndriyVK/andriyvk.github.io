title: Scanned price list to a spreadsheet - rows, prices and article codes through one API call
description: Turn a scanned supplier price list or invoice into a CSV table with one API call. A real run on a tilted scan, checked cell by cell, with the code and the price.
date: 2026-12-24
lang: en
slug: scanned-price-list-to-csv
pair: skan-prais-lysta-v-tablytsiu
---
A supplier sends a price list as a scan, and a shop needs rows: code, name, price, stock. This guide turns such a page
into a CSV file in one API call. The run below is from 24 December 2026; the supplier and the prices are invented for the example.

> Disclosure: I built the tool used here, [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown)
> on Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The scan

![Scanned price list: 14 products, five columns](/assets/img/scanned-price-list.jpg)

## The call

```python
import csv
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://api.apify.com/v2/key-value-stores/avBU0IzNpOdeMQgfV/records/supplier-price-list.jpg"}],
    "ocrLanguages": ["ukr", "eng"],
    "codeAlphabet": "latin",   # the codes look like YA-1001
})
doc = next(client.dataset(run.default_dataset_id).iterate_items())

with open("price-list.csv", "w", newline="", encoding="utf-8-sig") as f:
    for table in doc["tables"]:
        csv.writer(f, delimiter=";").writerows(table)
print(doc["warnings"])
```

`utf-8-sig` tells Excel the encoding, and `;` is the list separator in Ukrainian regional settings.

## What came back

I prepared the page to look like a flatbed scan: tilted by about half a degree, with some noise. I compared every cell with the original:
**75 of 75 match** - codes, names, units, prices and stock. The first rows, exactly as returned:

```text
| Артикул | Назва | Од. | Ціна, грн | Залишок |
| --- | --- | --- | --- | --- |
| YA-1001 | Пряжа бавовна біла 50 г | шт | 68,50 | 140 |
| YA-1002 | Пряжа бавовна синя 50 г | шт | 68,50 | 95 |
| YA-1015 | Пряжа меринос сіра 100 г | шт | 214,00 | 38 |
| HK-2030 | Гачок алюмінієвий 3,0 мм | шт | 42,00 | 60 |
```

The same table is in `tables` as rows of cells, ready for a CSV file, a database or a shop import.

## Dots between the name and the price

![Price list with rows of dots between names and prices](/assets/img/price-list-dots.jpg)

Many price lists have no table at all: a name, a row of dots, a price. This one also comes back as a table. On
[a scan with 20 goods](https://andriyvk.github.io/assets/files/price-list-dots.jpg) **all 20 prices stood in a column of their own, each with the right value**:

```text
| Пряжа бавовна біла 50 г | 88,10 |
| --- | --- |
| Пряжа меринос сіра 100 г | 480,45 |
| Гачок алюмінієвий 3,0 мм | 357,60 |
| Спиці кругові 4,0 мм | 429,00 |
```

The code is the same, only the link changes.

## A full page: 480 cells

Real price lists are dense, so I also ran [a page with 60 rows and 8 columns](https://andriyvk.github.io/assets/files/price-list-480-cells.jpg).
All 60 rows came back with their 8 cells. Of the 236 prices and stock figures 235 match the original, and the last one is named
in `warnings`: `1 or 11`. Only five numbers of the page are named there, so the check takes a minute, not an evening.
Both pages were read in one run on 29 December 2026.

## Codes: tell it the alphabet

The letters A, B, C, E, H, K, M, O, P, T and X look the same in Latin and Cyrillic, yet a shop database treats them as
different. Set **Alphabet of article codes** to Latin or Cyrillic, and the codes come back in that alphabet. The codes
worth a second look are named in `warnings`, so you know where to start checking against the scan.

## Price

A scanned page costs $0.004; a run adds $0.001 with the default memory. This page is $0.005. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown) and press **Try for free**.
2. Paste a link to your scan into **Document URLs**, choose the OCR languages and **Alphabet of article codes**, press **Start**.
3. Apify's free plan includes $5 of usage every month.

What would you load into your shop first: a price list or an invoice?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Document to Markdown for AI](https://ladomsoft.com.ua/product/apify-document-to-markdown/) has a page there, in Ukrainian.

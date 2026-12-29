title: Read a crumpled receipt with Python: the QR code, date and total that usual scanners miss
description: A receipt from a pocket is bent, folded and half in shadow, and its QR code no longer scans. How a grid that follows the folds reads it, with code, examples and a comparison.
date: 2026-12-28
lang: en
slug: crumpled-receipt-qr-code-ocr-python
---
A receipt spends a week in a pocket. When you need it, the paper is bent, there is a fold right across the QR code, and
the phone finds nothing. The code is still there, only the squares have moved. I wrote a decoder for such paper: it
follows the folds, straightens the code and reads it. Here is how it works, and a script that turns photos of receipts
into dates, numbers and totals.

> Disclosure: I built the tool used here, [Image to Text OCR](https://apify.com/ai_admin/image-to-text-ocr) on Apify. Its
> source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## Three receipts that do not scan

![Three crumpled receipts with folds and shadows across the QR codes](/assets/img/crumpled-receipts.jpg)

The shops and the numbers are invented, and the folds, shadows and tilt are drawn. A usual decoder finds no code on any
of the three.

## The script

```python
from apify_client import ApifyClient

BASE = "https://andriyvk.github.io/assets/files/crumpled-receipt-"
client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/image-to-text-ocr").call(run_input={
    "sources": [{"url": f"{BASE}{n}.jpg"} for n in (1, 2, 3)],
    "languages": ["ukr", "eng"],
    "detectCodes": True,      # QR codes and barcodes
    "extractFields": True,    # date, number, total...
})
for page in client.dataset(run.default_dataset_id).iterate_items():
    f = page["fields"]
    print(f["date"], f["time"], f["number"], f["total"], f["currency"], f["totalConfirmed"])
    print("  ", page["codes"][0]["text"])
```

Install the library with `pip install apify-client`. The output:

```text
2026-12-21 18:34 274551 238.67 UAH True
   https://cabinet.tax.gov.ua/cashregs/check?date=20261221&time=1834&id=274551&sm=238.67&fn=3001290011
2026-12-07 18:34 31875 120 UAH True
   https://cabinet.tax.gov.ua/cashregs/check?date=20261207&time=1834&id=31875&sm=120.00&fn=3001290022
2026-12-27 18:34 36993 264.6 UAH True
   https://cabinet.tax.gov.ua/cashregs/check?date=20261227&time=1834&id=36993&sm=264.60&fn=3001290033
```

All three codes are read, and the date, number and total agree with the print. Ukrainian fiscal receipts carry these
values inside the QR code, so the code confirms the total: that is the `True` at the end.

## How the decoder follows the folds

![A crumpled code, the grid bent along the folds, and the straightened code](/assets/img/bent-qr-steps.png)

1. **Find the corners.** Three square marks show where the code is. If one of them is torn or faded, its place is worked
   out from the other two.
2. **Bend the grid.** A flat code is an even grid of small squares. The decoder lays such a grid over the photo and bends
   it until every square sits in the middle of its cell.
3. **Straighten and read.** The code is redrawn flat and goes to a standard decoder. A QR code carries its own error
   check, so a wrong reading is refused, and you get either the right text or nothing.

## How much it helps

I compared it with a usual decoder: a good open-source one, which this tool also uses for flat codes and for the last
step. Each row is 50 drawn photos of receipts with folds, shadows, tilt and camera noise:

| Paper | This tool | Usual decoder |
|---|---|---|
| Crumpled | **49** | 45 |
| Heavily crumpled | **31** | 20 |
| Very heavily crumpled | **24** | 4 |
| One corner of the code is gone | **31** | 0 |

The harder the paper, the bigger the difference: **on the worst photos this tool read six times as many codes, 24 against
4, and with a corner gone 31 against none**. On another set with sharper waves the crumpled row was 38 against 8 of
40. In both sets together **no code was read wrongly**. It also read the codes on three real receipts from a pocket, 3 of
3; I do not show those photos, because they carry personal data.

## When the QR code is not enough

The text is read too, and `extractFields` collects the number, date, seller, tax and total from it. `totalConfirmed` is
`true` when another number on the page agrees with the total: the QR code, net plus tax, or cash minus change. Let the
confirmed ones through and open the rest.

Refunds come with `documentType: "refund"` and a negative total, so they do not end up among your expenses. When two
receipts lie on one photo, or the QR code and the print disagree, the total stays unconfirmed and the reason is in
`warnings`.

## Checked for extra words and for lost photos

For accounting an invented figure is worse than an empty cell. So I also test the other way round: photos without text, noise and
patterns. They gave no words at all.

Every photo gets a `status`: `ok`, `low_confidence`, `unread` or `blank`. A receipt that could not be read is marked `unread`,
not `blank`, so it does not vanish from the table without a trace. Set `minConfidence`, switch on `failOnProblems`, and
the run itself tells you that some photos need a look.

The reading gets better with each version. On 140 hard receipt photos from the open set
[CORD](https://huggingface.co/datasets/naver-clova-ix/cord-v2) (CC BY 4.0) it now reads **1,007 words correctly, up from
901** in the version before this update.

## Invoices go into the same table

The same run takes invoices. Add these lines to write a CSV:

```python
import csv

columns = ["number", "date", "seller", "sellerTaxId", "currency", "subtotal", "tax", "total", "totalConfirmed"]
with open("invoices.csv", "w", newline="", encoding="utf-8") as f:
    table = csv.DictWriter(f, columns, extrasaction="ignore")
    table.writeheader()
    for page in client.dataset(run.default_dataset_id).iterate_items():
        table.writerow(page["fields"] or {})
```

I ran it on 26 test pages of an open set, [Invoices (Sparrow)](https://huggingface.co/datasets/katanaml-org/invoices-donut-data-v1)
by Katana ML (MIT license), and compared the file with the pages. **All 26 numbers, dates, sellers, net sums, taxes and
totals are right.** The first rows:

```text
number,date,seller,sellerTaxId,currency,subtotal,tax,total,totalConfirmed
97159829,2015-09-18,Bradley-Andrade,985-73-8194,USD,889.2,88.92,978.12,True
13194726,2021-05-29,Hopkins and Sons,952-73-7223,USD,581.93,58.19,640.12,True
62517865,2015-06-02,Trujillo-Hunt,992-71-8540,USD,8.5,0.85,9.35,True
```

## Price

One photo costs $0.005 on Apify's free plan and from $0.004 on paid ones. The text, QR codes, barcodes and fields are
included. The three receipts above cost $0.016 on the free plan together with the start of the run. A fair price, with no
hidden extras.

## Try it in two minutes

1. Open [Image to Text OCR](https://apify.com/ai_admin/image-to-text-ocr) and press **Try for free**.
2. Put a link to a photo of a receipt into **Image or PDF URLs** and switch on **QR codes and barcodes** and **Receipt and
   invoice fields**. Share links from Google Drive and Dropbox work.
3. Press **Start** and look at `codes` and `fields`. Apify's free plan includes $5 of usage every month.

What is the worst receipt in your wallet right now, and would you try it?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Image to Text OCR](https://ladomsoft.com.ua/product/apify-image-to-text-ocr/) has a page there, and there is [a short guide to crumpled receipts](https://ladomsoft.com.ua/zimiatyi-chek-qr-kod/), both in Ukrainian.

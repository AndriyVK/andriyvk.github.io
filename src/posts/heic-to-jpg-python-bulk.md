title: Convert HEIC to JPG in Python in bulk: true iPhone colours and no GPS in the files
description: iPhone photos often come out paler as JPG, and may tell where they were taken. A script that converts a batch, keeps the colours and leaves the place out, with a check.
date: 2026-12-29
lang: en
slug: heic-to-jpg-python-bulk
---
A folder of iPhone photos has to become JPG for a site or a shop. Two things go wrong without a word: the colours turn paler,
and the place where the photo was taken can travel along inside the file. Here is a script that converts the whole batch,
keeps the colours, leaves the place out, and then checks the files.

On 161 real files **all 161 came out in the right size and the right way up, the colours stayed, and the place, which was inside 84 of
them, was in none**.

> Disclosure: I built the tool used here, [PDF to Image & Image Converter](https://apify.com/ai_admin/pdf-image-converter) on
> Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## Why the colours fade

![Knitwear, gerberas, macaw feathers and terry towels: in each photo the colours are faded left of the line and kept right of it](/assets/img/heic-colours-faded-kept.jpg)

*Generated photos. Left of the line the colour profile is dropped, right of it the same file is converted by the tool.*

An iPhone saves photos in a wide colour space, Display P3. The numbers in the file mean richer colours than the same numbers in
an ordinary JPG. If a converter copies the numbers and drops the note about the colour space, reds and greens fade. The tool
converts the colours to sRGB first, so the photo on the site stays close to what the phone showed.

## The script

```python
from apify_client import ApifyClient

BASE = "https://andriyvk.github.io/assets/files/"
client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/pdf-image-converter").call(run_input={
    "sources": [{"url": BASE + name} for name in ("mug.heic", "bag.heic", "toy.heic")],
    "outputFormat": "jpg",
    "quality": 85,
    "maxWidth": 1200,     # 0 keeps the size
    "keepDate": True,     # the date of the photo stays, the place never does
})
items = list(client.dataset(run.default_dataset_id).iterate_items())
```

Install the library with `pip install apify-client pillow`. The three samples are mine: the products are drawn, and the coordinates
inside point to the middle of an ocean. `zipAll` adds one ZIP with everything, free.

## Check: no place inside, the photo upright

```python
import io, urllib.request
from PIL import Image

def show(name, data):
    exif = Image.open(io.BytesIO(data)).getexif()
    print(name, "place:", bool(exif.get_ifd(0x8825)), "date:", exif.get_ifd(0x8769).get(36867))

for item in items:
    file = item["files"][0]
    show(file["key"], urllib.request.urlopen(file["url"]).read())
```

```text
0001-mug.jpg place: False date: 2026:12:20 10:30:00
0002-bag.jpg place: False date: 2026:12:21 10:31:00
0003-toy.jpg place: False date: 2026:12:22 10:32:00
```

`place` is False for every file. The bag was saved lying on its side, as phones do, and came out upright.

## 161 files from the open web

I ran the code of the tool on 161 files named HEIC or HEIF from an open archive, most of them from iPhones of 22 models:

| Check | Result |
|---|---|
| Converted, with the right size and the right way up | **161 of 161** |
| Files with the place inside, before | 84 |
| Files with the place inside, after | **0** |
| Colour difference on the 129 wide-colour photos, without the conversion | 18.2 of 255 |
| The same, with it | **2.1** |

The difference is measured on the most changed 1% of each photo; 2 is what JPG compression alone does.

## What else it takes

- **AVIF, PNG, WebP, TIFF, GIF and BMP** go into the same list, and PDF pages too.
- **Other outputs:** WebP for a site, PNG, TIFF, or one PDF with all photos.
- **Share links as they are:** Google Drive and Dropbox links from the "Copy link" button.
- **A file that cannot be opened** gets an `error` field and is free.

## Price

One image costs $0.0025 on Apify's free plan and from $0.002 on paid ones, plus $0.001 for a run. The three samples cost
$0.0085, and a hundred photos about 25 cents. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [PDF to Image & Image Converter](https://apify.com/ai_admin/pdf-image-converter) and press **Try for free**.
2. Put links to your photos into **File URLs** and choose **jpg** as the output format.
3. Press **Start** and download the files or the ZIP. Apify's free plan includes $5 of usage every month.

Did your product photos ever look duller on the site than on the phone?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [PDF to Image & Image Converter](https://ladomsoft.com.ua/product/apify-pdf-image-converter/) has a page there, and there is [a short guide for shop owners](https://ladomsoft.com.ua/pdf-kataloh-heic-u-foto-dlia-mahazynu/), both in Ukrainian.

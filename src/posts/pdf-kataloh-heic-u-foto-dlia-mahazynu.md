title: PDF-каталог і фото HEIC з iPhone - у JPG для магазину одним запуском
description: Як перетворити сторінки PDF-каталогу постачальника й фото HEIC з iPhone на JPG потрібної ширини та забрати все одним ZIP. Справжній запуск, код і ціна.
date: 2026-12-24
lang: uk
slug: pdf-kataloh-heic-u-foto-dlia-mahazynu
---
Постачальник надіслав каталог у PDF, а фото товару зроблено на iPhone і збережено як HEIC. Для сторінки магазину
зручніший JPG. Тут обидва файли перетворюються одним запуском. Запуск нижче зроблено 24 грудня 2026 року; каталог і
фото я підготував для прикладу.

> Розкриття: інструмент, який тут використано, [PDF to Image & Image Converter](https://apify.com/ai_admin/pdf-image-converter)
> на Apify, зробив я. Код відкритий: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [PDF to Image & Image Converter](https://apify.com/ai_admin/pdf-image-converter), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть посилання на PDF чи фото у полі **File URLs** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Що вийшло

![Дві сторінки каталогу й фото товару після перетворення на JPG](/assets/img/catalog-heic-to-jpg.jpg)

| Було | Стало |
|---|---|
| `supplier-catalog.pdf`, 2 сторінки | 2 файли JPG, 1200 x 1696 |
| `IMG_0042.heic`, 3024 x 4032 | JPG, 1200 x 1600 |
| усе разом | `all-files.zip` з трьома файлами |

## Виклик

```python
import urllib.request
from apify_client import ApifyClient

STORE = "https://api.apify.com/v2/key-value-stores/avBU0IzNpOdeMQgfV/records/"
client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/pdf-image-converter").call(run_input={
    "sources": [{"url": STORE + "supplier-catalog.pdf"}, {"url": STORE + "IMG_0042.heic"}],
    "outputFormat": "jpg",
    "maxWidth": 1200,   # ширина для сторінки товару
    "zipAll": True,
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    for f in item["files"]:
        print(f["key"], f["bytes"])
        urllib.request.urlretrieve(f["url"], f["key"])
```

```text
0001-supplier-catalog-p0001.jpg 100675
0001-supplier-catalog-p0002.jpg 96808
0002-IMG_0042.jpg 56653
all-files.zip 152799
```

## Корисні налаштування

- **PDF pages** - потрібні сторінки каталогу, наприклад `1-3,5`.
- **DPI for PDF pages** - 150 для сайту, 300 для друку.
- **Output format** - PNG, JPG, WebP або TIFF; `pdf` збирає фото назад у PDF.
- **Max width (px)** - однакова ширина для всіх фото магазину, пропорції зберігаються.

**Фото лишаються яскравими, а місце зйомки - вашим.** iPhone знімає в широкому кольорі, і після звичайного перетворення фото товару часто
блідне. Тут кольори перераховуються для сайту, тож на сторінці вони близькі до того, що показує телефон. Координати, які телефон записує у фото, у
готовий файл не потрапляють: покупець не дізнається, де ви знімали товар. На 161 справжньому фото координати були у 84, після перетворення - у жодному.

Посилання «Копіювати» з Google Drive і Dropbox теж підходять, якщо доступ відкрито всім, хто має посилання.

## Ціна

Сторінка PDF або одне фото - $0,0025 на безкоштовному плані й від $0,002 на платних, запуск додає $0,001 зі стандартною памʼяттю. ZIP входить у ціну. Приклад із трьома
картинками - $0,0085 на безкоштовному плані. Справедлива ціна, без прихованих доплат.

## Спробувати за дві хвилини

1. Відкрийте [PDF to Image & Image Converter](https://apify.com/ai_admin/pdf-image-converter) і натисніть **Try for free**.
2. Вставте посилання на свій каталог або фото з iPhone.
3. Натисніть **Start** і відкрийте вкладку **Output**; щоб отримати готові картинки одним архівом, увімкніть ZIP.

Безкоштовний план Apify містить $5 щомісяця, цього досить, щоб перевірити на своїх даних.

Що у вас зараз лежить у PDF, хоча мало б бути на сторінці товару?

Фото з iPhone не приймає ваш сайт? Те саме без коду: [HEIC у JPG для картки товару](https://ladomsoft.com.ua/pdf-kataloh-heic-u-foto-dlia-mahazynu/).

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка PDF to Image & Image Converter українською](https://ladomsoft.com.ua/product/apify-pdf-image-converter/), а поруч - плагіни для інтернет-магазинів.

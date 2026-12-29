title: Скан прайс-листа в таблицю - рядки, ціни й артикули одним викликом API
description: Як одним викликом API перетворити скан прайс-листа чи накладної на таблицю CSV. Справжній запуск на нахиленому скані з перевіркою кожної клітинки, код і ціна.
date: 2026-12-24
lang: uk
slug: skan-prais-lysta-v-tablytsiu
pair: scanned-price-list-to-csv
---
Постачальник надсилає прайс сканом, а магазину потрібні рядки: артикул, назва, ціна, залишок. Тут така сторінка
перетворюється на файл CSV одним викликом API. Запуск нижче зроблено 24 грудня 2026 року; постачальника й ціни вигадано.

> Розкриття: інструмент, який тут використано, [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown)
> на Apify, зробив я. Код відкритий: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть посилання на файл у полі **Document URLs** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Скан

![Скан прайс-листа: 14 товарів, пʼять стовпців](/assets/img/scanned-price-list.jpg)

## Виклик

```python
import csv
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://api.apify.com/v2/key-value-stores/avBU0IzNpOdeMQgfV/records/supplier-price-list.jpg"}],
    "ocrLanguages": ["ukr", "eng"],
    "codeAlphabet": "latin",   # коди на зразок YA-1001
})
doc = next(client.dataset(run.default_dataset_id).iterate_items())

with open("price-list.csv", "w", newline="", encoding="utf-8-sig") as f:
    for table in doc["tables"]:
        csv.writer(f, delimiter=";").writerows(table)
print(doc["warnings"])
```

`utf-8-sig` підказує Excel кодування, а `;` - роздільник списку в українських регіональних налаштуваннях.

## Що повернулося

Сторінку я підготував як скан із планшетного сканера: нахил приблизно пів градуса і шум. Я звірив кожну клітинку з оригіналом: **збіглися 75 із 75** -
артикули, назви, одиниці, ціни й залишки. Перші рядки, дослівно з відповіді:

```text
| Артикул | Назва | Од. | Ціна, грн | Залишок |
| --- | --- | --- | --- | --- |
| YA-1001 | Пряжа бавовна біла 50 г | шт | 68,50 | 140 |
| YA-1002 | Пряжа бавовна синя 50 г | шт | 68,50 | 95 |
| YA-1015 | Пряжа меринос сіра 100 г | шт | 214,00 | 38 |
| HK-2030 | Гачок алюмінієвий 3,0 мм | шт | 42,00 | 60 |
```

Та сама таблиця є в полі `tables` рядками клітинок: для CSV, бази даних чи завантаження в магазин.

## Артикули: підкажіть абетку

Літери A, B, C, E, H, K, M, O, P, T і X однакові на вигляд у латиниці та кирилиці, а для бази магазину це різні знаки.
Укажіть в **Alphabet of article codes** значення Latin або Cyrillic, і артикули повернуться саме цією абеткою. Артикули,
на які варто глянути ще раз, названо в `warnings`: видно, звідки почати звірку зі сканом.

## Ціна

Сторінка скану коштує $0,004, запуск додає $0,001 зі стандартною памʼяттю. Ця сторінка - $0,005. Справедлива ціна, без
прихованих доплат.

## Спробуйте за дві хвилини

1. Відкрийте [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown) і натисніть **Try for free**.
2. Вставте посилання на скан у **Document URLs**, виберіть мови OCR і **Alphabet of article codes**, натисніть **Start**.
3. Безкоштовний план Apify містить $5 щомісяця.

Що ви завантажили б у магазин першим: прайс чи накладну?

Таблиця готова, а товари ще не в магазині? [Як завантажити прайс постачальника у WooCommerce](https://ladomsoft.com.ua/prais-postachalnyka-zi-skanu-u-tovary/).

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Document to Markdown for AI українською](https://ladomsoft.com.ua/product/apify-document-to-markdown/), а поруч - плагіни для інтернет-магазинів.

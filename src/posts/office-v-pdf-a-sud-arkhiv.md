title: Word, Excel і PowerPoint у PDF/A через API - для архіву та суду
description: Як пакетно перетворити DOCX, XLSX і PPTX українською на PDF/A-2b одним викликом API - справжній запуск, що я перевірив у файлі, і ціна.
date: 2026-11-07
lang: uk
slug: office-v-pdf-a-sud-arkhiv
pair: office-to-pdf-a-archive
---
Архіви, системи документообігу та деякі портали приймають лише PDF/A - PDF, у якому вбудовано всі шрифти і немає
нічого, що залежить від комп'ютера читача. Коли таких файлів ціла папка - договори, таблиці,
презентації, - [Office to PDF](https://apify.com/ai_admin/office-to-pdf) перетворює їх одним викликом. Усі результати нижче - зі справжнього запуску 7 листопада 2026 року.

> Розкриття: інструмент, про який ідеться, - [Office to PDF Converter](https://apify.com/ai_admin/office-to-pdf) на
> Apify - зробив я. Усередині LibreOffice в контейнері. Код відкритий:
> [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Office to PDF Converter](https://apify.com/ai_admin/office-to-pdf), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть посилання на документ у полі **Document URLs** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Один виклик - кілька файлів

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
    "pdfA": True,          # PDF/A-2b замість звичайного PDF
    "mergeIntoOne": True,  # ще й один merged.pdf у порядку списку (безкоштовно)
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item.get("fileName", "merged"), item["pages"], "сторінок", item["pdfUrl"])
```

Два файли-зразки публічні, тож код працює як є. Формати: DOCX, DOC, ODT, RTF, TXT, HTML, XLSX, XLS, ODS, CSV, PPTX,
PPT, ODP і зображення.

## Справжній результат

```text
doc-uk.docx    1 page   44,040 bytes  pdfA: true
sheet-uk.xlsx  2 pages  32,574 bytes  pdfA: true
merged.pdf     3 pages  34,927 bytes  documents: 2
```

## Що я перевірив у PDF

Файл із написом «PDF/A» не завжди ним є, тож я відкрив результат із Word:

- **Позначка PDF/A є:** у метаданих XMP - `pdfaid:part 2`, `pdfaid:conformance B`, тобто PDF/A-2b.
- **Усі шрифти вбудовані** (`pdffonts`: `emb yes` для кожного). У цьому й суть PDF/A: файл виглядає однаково на будь-
  якому комп'ютері, і через десять років теж.
- **Кирилиця - справжній текст,** а не картинка: `pdftotext` повертає «Звіт про постачання», «Склад у Львові отримав
  1240 палет…», тож пошук в архіві його знайде.
- **Рядки й сторінки лишаються на місці.** Замість Calibri і Cambria, шрифтів Microsoft, у файл вбудовано вільні Carlito і Caladea
  з тією самою шириною літер: текст розривається там само, лише малюнок літер трохи інший.

Почніть з одного свого файлу: безкоштовного плану Apify для цього досить. Подивіться на PDF, покажіть його архіву чи порталу,
а потім обробіть усю папку.

## Для «Електронного суду»

PDF/A доречний для додатків і доказів, які мають довго зберігатися й однаково відкриватися. Саму заяву чи клопотання набирайте
у вбудованому редакторі системи: за практикою адвокатів (січень 2026) суди визнають процесуальний документ, поданий окремим
PDF-додатком, непідписаним. У матеріалах про вимоги до вкладень, які я знайшов, ідеться про формати й розмір файлів, а не саме
про PDF/A; актуальні вимоги - в положенні про підсистему.

## Ціна

**$10 за 1000 документів на безкоштовному плані Apify, від $8 на платних**, незалежно від кількості сторінок; об'єднання безкоштовне; файл, який не вдалося
конвертувати, не оплачується; кожен запуск - ще $0,002. Запуск вище коштував 2,2 цента на безкоштовному плані. Справедлива ціна, без прихованих доплат.

## Для суду й архіву

PDF/A відповідає за зберігання файлу. Якщо потрібен ще й кваліфікований електронний підпис, підпишіть готовий PDF/A
своїм засобом підпису.

## Для ШІ-агентів

Конвертер доступний і як інструмент MCP: `https://mcp.apify.com?tools=ai_admin/office-to-pdf` - Claude, Cursor чи
інший клієнт MCP може перетворити підготовлені файли на PDF/A.

## Спробувати за дві хвилини

1. Відкрийте [Office to PDF Converter](https://apify.com/ai_admin/office-to-pdf) і натисніть **Try for free**.
2. Поле вводу вже заповнене робочим прикладом: натисніть **Start** або вставте посилання на власні файли.
3. Безкоштовний план Apify щомісяця дає $5 на використання - цього досить, щоб перевірити інструмент на своїх даних.

Готуєте папку для суду чи архіву самі, без коду? [Договори й акти в PDF/A, крок за кроком](https://ladomsoft.com.ua/office-v-pdf-a-sud-arkhiv/).

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Office to PDF & PDF/A українською](https://ladomsoft.com.ua/product/apify-office-to-pdf/), а поруч - плагіни для інтернет-магазинів.

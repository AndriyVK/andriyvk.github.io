title: Наукові PDF у Markdown для RAG - дві колонки в порядку читання, розділи й таблиці
description: Як одним викликом API перетворити наукову статтю у дві колонки на чистий Markdown і фрагменти з назвою розділу. Справжній запуск на відкритій статті з перевіркою речення за реченням, код і ціна.
date: 2026-12-24
lang: uk
slug: naukovi-pdf-v-markdown-dlia-rag
pair: research-pdf-to-markdown-for-rag
---
Наукову статтю верстають у дві колонки, а системі зі ШІ потрібен один потік тексту: ліва колонка, потім права, з
розділами й таблицями на своїх місцях. Тут такий PDF перетворюється на Markdown і готові фрагменти одним викликом API.
Запуск нижче зроблено 25 грудня 2026 року.

> Розкриття: інструмент, який тут використано, [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown)
> на Apify, зробив я. Код відкритий: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть посилання на файл у полі **Document URLs** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Виклик

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://arxiv.org/pdf/2309.15217"}],
    "chunkSize": 1500,             # фрагменти до 1500 знаків
    "removeHeadersFooters": True,  # без колонтитулів і номерів сторінок
})
for doc in client.dataset(run.default_dataset_id).iterate_items():
    print(doc["textPages"], len(doc["tables"]), len(doc["chunks"]))
    for chunk in doc["chunks"]:
        print(chunk["index"], chunk["page"], chunk["heading"], len(chunk["text"]))
```

Стаття - *Ragas: Automated Evaluation of Retrieval Augmented Generation*, Shahul Es та співавтори
([arXiv 2309.15217](https://arxiv.org/abs/2309.15217), CC BY 4.0): вісім сторінок, дві колонки, чотири таблиці.

## Колонки в порядку читання

Я взяв кожне речення статті в порядку читання і пошукав його в Markdown, ціле й без розривів: **180 зі 182 речень на
місці слово в слово**. Слова, розбиті переносом у кінці рядка, з'єднано, а речення, що продовжується в сусідній колонці
чи на наступній сторінці, лишається одним реченням.

## Розділи стають заголовками, фрагменти знають свій розділ

```text
## Abstract
## 1 Introduction
## 2 Related Work
## 3 Evaluation Strategies
## 4 The WikiEval Dataset
## 5 Experiments
## 6 Conclusions
## References
## A Examples from WikiEval
```

Підрозділи на кшталт «3.1» отримують наступний рівень. Фрагменти теж підписано: перший, з анотацією, - назвою
статті, решту - назвою розділу:

```text
index  page  heading                    characters
4      2     2 Related Work             1477
7      2     3 Evaluation Strategies    1469
14     5     5 Experiments              1493
```

Це поле корисне одразу: покажіть розділ поруч із відповіддю, шукайте в «Experiments» або залиште список літератури поза
векторною базою:

```python
chunks = [c for c in doc["chunks"] if c["heading"] != "References"]
```

## Кожен фрагмент знає свою сторінку

`page` і `pageEnd` - сторінки, де фрагмент починається й закінчується, тож відповідь може послатися на точне місце в
PDF. У записі є ще поле `pages`, рядок на кожну сторінку: як прочитано текст і скільки знаків вийшло. Ось тестовий
файл із двома сторінками тексту, сканом і порожнім аркушем:

```text
page 1  text   4235 characters
page 2  text   4851 characters
page 3  ocr    3842 characters
page 4  blank     0 characters
```

Кожен рядок має ще й `status`, а скановані сторінки - `confidence` від 0 до 100. Сторінки з текстом, скани й порожні аркуші мають кожен свою позначку, а сторінку з рисунком і майже без тексту названо в `warnings`.
Одного погляду досить, щоб побачити, чи весь документ потрапив у вашу базу.

## Таблиці лишаються таблицями

У статтях таблиці зазвичай розкреслено кількома горизонтальними лініями. Усі чотири таблиці цієї статті повернулися і в
Markdown, і рядками клітинок у `tables`. Таблиця 1, саме така, як її повернув запуск:

```text
|  | Faith. | Ans. Rel. | Cont. Rel. |
| --- | --- | --- | --- |
| Ragas | 0.95 | 0.78 | 0.70 |
| GPT Score | 0.72 | 0.52 | 0.63 |
| GPT Ranking | 0.54 | 0.40 | 0.52 |
```

Кожне число збігається з PDF.

Довга таблиця не вміщується в один фрагмент, тому ділиться між рядками, і **рядок заголовків повторюється в кожному
фрагменті**: модель завжди бачить, що означають стовпці. Перевірено на таблиці із 70 рядків на двох сторінках: з
`chunkSize` 1500 вийшло два фрагменти, обидва із заголовками, жоден рядок не загубився й не повторився.
Для таблиці з дуже довгими назвами стовпців візьміть більший `chunkSize`: заголовки повторюються, якщо займають до
половини фрагмента.

## Перевірте документ, перш ніж він потрапить у базу

Сторінку, яку не прочитано, потім важко помітити: модель просто відповість без неї. Тож перевіряйте документ на вході.
Назвіть слово, яке ви знаєте, за бажання його сторінку, і слово, якого там бути не повинно:

```python
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://arxiv.org/pdf/2309.15217"}],
    "chunkSize": 1500,
    "removeHeadersFooters": True,
    "expectedWords": ["Faithfulness", {"word": "WikiEval", "page": 5}],
    "absentWords": ["Copernicus"],
    "failOnProblems": True,    # якщо перевірку не пройдено, запуск завершиться як FAILED
})
report = client.key_value_store(run.default_key_value_store_id).get_record("REPORT")["value"]
print("passed:", report["passed"], "- pages ok:", report["ok"], "of", report["pages"])
```

```text
passed: True - pages ok: 8 of 8
```

Друга перевірка така ж важлива, як перша: вона показує, що нічого зайвого не додано. Коли щось не так, `problems` у тому
самому звіті називає файл, сторінку й причину, а результати зберігаються.

## Ваша власна бібліотека

Додайте в `sources` стільки посилань, скільки потрібно: arXiv, посилання «Поділитися» з Google Drive і Dropbox («Усі, хто
має посилання»), скани, файли Word. `pageRange` бере потрібні сторінки, наприклад `"1-8"`, щоб пропустити додатки. У
n8n чи Make викликайте Actor вузлом Apify з тим самим входом; для ШІ-агента
`https://mcp.apify.com?tools=ai_admin/document-to-markdown` з вашим токеном Apify додає його як інструмент MCP.

## Ціна

Сторінка, прочитана з текстового шару, коштує $0,0025 на безкоштовному плані і $0,0015-0,002 на платних; запуск додає
$0,001 із пам'яттю за замовчуванням. Ця стаття на вісім сторінок - $0,021 на безкоштовному плані. Таблиці й фрагменти
входять у ціну. Справедлива ціна, без прихованих доплат.

## Спробуйте за дві хвилини

1. Відкрийте [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown) і натисніть **Try for free**.
2. Вставте посилання на статтю в **Document URLs**, задайте **RAG chunk size** і натисніть **Start**.
3. Безкоштовний план Apify щомісяця дає $5 - цього вистачить для вашого списку літератури.

Які статті ви першими додали б до своєї бази знань?

Треба просто прочитати одну статтю у дві колонки, без програмування? Ось [коротка інструкція для читача](https://ladomsoft.com.ua/naukovi-pdf-v-markdown-dlia-rag/).

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Document to Markdown for AI українською](https://ladomsoft.com.ua/product/apify-document-to-markdown/), а поруч - плагіни для інтернет-магазинів.

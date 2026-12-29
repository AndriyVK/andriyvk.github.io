title: Українська озвучка тексту через API - природні голоси, MP3 і субтитри
description: Як одним викликом API перетворити український текст, статтю чи файл DOCX/PDF на природне мовлення - три українські нейроголоси, MP3 і SRT, справжній запуск, який можна послухати, ціна та обмеження.
date: 2026-11-07
lang: uk
slug: ukrainska-ozvuchka-tekstu-api
pair: ukrainian-text-to-speech-api
---
Добрих українських голосів у сервісах синтезу мовлення мало: багато сервісів їх не мають зовсім, а відкриті голоси
часто ставлять наголос не туди. Тут - один виклик API, що перетворює український текст на MP3 із субтитрами, і зразок,
який можна прослухати просто на цій сторінці. Запуск - 7 листопада 2026 року.

> Розкриття: інструмент, про який ідеться, - [Text to Speech](https://apify.com/ai_admin/text-to-speech) на Apify -
> зробив я. Голоси працюють усередині нього (нейромоделі [Piper](https://github.com/OHF-Voice/piper1-gpl)), тож жодного
> іншого сервісу чи вашого ключа не потрібно. Код відкритий:
> [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Text to Speech](https://apify.com/ai_admin/text-to-speech), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть свій текст у полі **Text** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Спершу послухайте

<audio controls preload="none" src="/assets/audio/tts-uk-tetiana.mp3"></audio>

Голос `uk_UA-tetiana-high`, швидкість 1.12, MP3. Це файл саме такий, яким його повернув API, без обробки.

## Виклик

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/text-to-speech").call(run_input={
    "text": "Добрий день! Це український голос, створений нейромережею.\n\n"
            "Він читає статті, документи та субтитри природно і без акценту.",
    "voice": "uk_UA-tetiana-high",   # або uk_UA-mykyta-high, uk_UA-oleksa-high
    "speed": 1.12,
    "format": "mp3",                 # mp3, wav або ogg
    "subtitles": True,               # SRT і VTT, безкоштовно
})
item = next(client.dataset(run.default_dataset_id).iterate_items())
print(item["durationSeconds"], item["audioUrl"], item["srtUrl"])
```

Замість `text` можна передати `sources` - посилання на файли TXT, Markdown, HTML, DOCX чи PDF,
по одному аудіофайлу на кожен. Повний приклад із файлами Word і PDF: [DOCX або PDF у MP3 із субтитрами](/uk/ozvuchka-docx-pdf-mp3-subtytry/).

## Справжній результат

```text
voice: uk_UA-tetiana-high   characters: 120   sentences: 3   durationSeconds: 10.59
```

І субтитри, що прийшли разом із ним, - по одному на речення, точно під звук:

```text
1
00:00:00,000 --> 00:00:01,068
Добрий день!

2
00:00:01,291 --> 00:00:04,240
Це український голос, створений нейромережею.

3
00:00:04,865 --> 00:00:10,589
Він читає статті, документи та субтитри природно і без акценту.
```

Увесь запуск зайняв 30 секунд, переважно запуск контейнера. Орієнтир: 750-900 знаків - це хвилина мовлення.

## Ціна

За кожну розпочату хвилину звуку: **$50 за 1000 хвилин для голосів `high`** (5 центів за хвилину) і $10 за 1000 для
голосів `medium`/`low` на безкоштовному плані Apify, від $40 і $8 на платних. Українські голоси: `tetiana`, `mykyta` і `oleksa` якості `high` і `mykyta` якості `medium`. Кожен запуск - ще $0,006. Зразок вище - одна розпочата хвилина, 5,6 цента разом із запуском на безкоштовному плані. Субтитри
безкоштовні.

## Для ШІ-агентів

`https://mcp.apify.com?tools=ai_admin/text-to-speech` додає голос як інструмент MCP - агент може написати текст і
віддати готовий звук.

## Спробувати за дві хвилини

1. Відкрийте [Text to Speech](https://apify.com/ai_admin/text-to-speech) і натисніть **Try for free**.
2. Поле вводу вже заповнене робочим прикладом: натисніть **Start** або вставте власний текст.
3. Безкоштовний план Apify щомісяця дає $5 на використання - цього досить, щоб перевірити інструмент на своїх даних.

Робите ролик для товару? [Голос без диктора і мікрофона](https://ladomsoft.com.ua/ukrainska-ozvuchka-tekstu-api/) - те саме покроково й без коду.

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Text to Speech (TTS) українською](https://ladomsoft.com.ua/product/apify-text-to-speech/), а поруч - плагіни для інтернет-магазинів.

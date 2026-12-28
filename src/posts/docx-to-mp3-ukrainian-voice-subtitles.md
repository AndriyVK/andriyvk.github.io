title: DOCX or PDF to MP3 with subtitles - a Ukrainian voice by API
description: Send a link to a Word or PDF document and get an MP3 read by a Ukrainian neural voice plus SRT subtitles. A real run on a one-page memo - the call, the audio, the subtitles and the price.
date: 2026-12-23
lang: en
slug: docx-to-mp3-ukrainian-voice-subtitles
pair: ozvuchka-docx-pdf-mp3-subtytry
---
A memo, an instruction or a chapter of a course often exists only as a Word file. This guide turns such a file into an
MP3 read by a Ukrainian voice, with subtitles timed to every sentence - in one API call, without copying the text out
of the document. The run below is from 23 December 2026.

> Disclosure: I built the tool used here, [Text to Speech](https://apify.com/ai_admin/text-to-speech) on Apify. The
> voices run inside it ([Piper](https://github.com/OHF-Voice/piper1-gpl) neural models), so no other service and no
> key of yours is involved.

## Listen first

<audio controls preload="none" src="/assets/audio/tts-docx-mykyta.mp3"></audio>

A one-page memo «Пам'ятка: що зробити до відключення світла» (930 characters, a heading, three sections with bullet
lists), voice `uk_UA-mykyta-medium`, MP3. The file is exactly as the API returned it.

## The call

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/text-to-speech").call(run_input={
    "sources": [
        {"url": "https://example.com/memo.docx"},   # one audio file per link
        {"url": "https://example.com/memo.pdf"},
    ],
    "voice": "uk_UA-mykyta-medium",
    "format": "mp3",          # mp3, wav or ogg
    "subtitles": True,        # SRT and VTT, free
})
for item in client.dataset(run.default_dataset_id).iterate_items():
    print(item["durationSeconds"], item["audioUrl"], item["srtUrl"])
```

Each link in `sources` is an object with a `url`. A share link from Google Drive, Google Docs or Dropbox works as it is - set
access to "Anyone with the link". A file in your own Apify key-value store works too.

## The real output

```text
characters: 930   sentences: 16   durationSeconds: 80.23   truncated: false
```

The headings and bullet points became separate sentences with short pauses, so the memo sounds like it reads on the
page. The subtitles, first cues:

```text
1
00:00:00,000 --> 00:00:03,007
Пам'ятка: що зробити до відключення світла

2
00:00:03,605 --> 00:00:08,249
Відключення простіше пережити, якщо підготуватися заздалегідь.

3
00:00:08,463 --> 00:00:13,304
Ця пам'ятка займає дві хвилини, а заощадити може цілий вечір.

4
00:00:13,903 --> 00:00:15,551
Заряд і зв'язок
```

The whole run took 22 seconds.

The same memo saved as PDF gave the same 930 characters and the same 16 sentences, 79.4 seconds
of audio (run of 23 December, version 0.1.20).

## Names and stress

The voice `uk_UA-mykyta-medium` already knows 144 common names - WhatsApp, Viber, monobank, Privat24, Nova Poshta,
Google Drive, PDF, IBAN and more - with no settings. A real run of 23 December (version 0.1.21) on this text:

```text
Надішліть номер накладної Nova Poshta у WhatsApp або Viber. Оплатити можна через monobank
чи Privat24 за IBAN, а рахунок прийде у PDF на Google Drive.
```

To check the audio independently, I ran it through Whisper speech recognition: it heard «нова пошта», WhatsApp,
Viber, «Монобанк», «Приват 24», PDF and Google Drive.

For your own names, terms and stress, use `pronunciations`:

```python
"pronunciations": ["Nova Poshta = Нова Пошта", "замок = з+амок"],
```

For Ukrainian voices the `+` goes before the stressed vowel. The subtitles keep the original spelling.

## Price

The voice `uk_UA-mykyta-medium` costs $0.01 on Apify's free plan and from $0.008 on paid ones for each started minute of each file, plus $0.006 per run with the
default memory. The memo above is 2 minutes: $0.02 + $0.006 on the free plan. Subtitles are free. Three more Ukrainian voices (`tetiana`, `mykyta`, `oleksa` in `high` quality) cost $0.05
per minute, from $0.04 on paid plans.

## From n8n, Make or an AI agent

Call the Actor from the Apify node in n8n or Make with the same input. `https://mcp.apify.com?tools=ai_admin/text-to-speech`
adds it as an MCP tool, so an agent can hand back the audio of a document it has just written.

## Try it in two minutes

1. Open [Text to Speech](https://apify.com/ai_admin/text-to-speech) and press **Try for free**.
2. Put a link to your DOCX or PDF in **Document URLs**, pick the voice **Ukrainian - Mykyta (fast)** and press **Start**.
3. Apify's free plan includes $5 of usage every month - enough to voice your own documents.

Which document would you turn into audio first?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Text to Speech (TTS)](https://ladomsoft.com.ua/product/apify-text-to-speech/) has a page there, in Ukrainian.

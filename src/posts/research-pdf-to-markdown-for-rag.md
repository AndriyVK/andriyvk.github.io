title: Research PDFs to Markdown for RAG - two columns in reading order, sections and tables
description: Turn a two-column research paper into clean Markdown and chunks labelled with their section, in one API call. A real run on an open paper, checked sentence by sentence, with the code and the price.
date: 2026-12-24
lang: en
slug: research-pdf-to-markdown-for-rag
pair: naukovi-pdf-v-markdown-dlia-rag
---
A research paper is written in two columns, and an AI pipeline needs one stream of text: the left column, then the
right one, with sections and tables in place. This guide turns such a PDF into Markdown and ready chunks in one API
call. The run below is from 25 December 2026.

> Disclosure: I built the tool used here, [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown)
> on Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The call

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://arxiv.org/pdf/2309.15217"}],
    "chunkSize": 1500,             # chunks of up to 1,500 characters
    "removeHeadersFooters": True,  # no running titles or page numbers
})
for doc in client.dataset(run.default_dataset_id).iterate_items():
    print(doc["textPages"], len(doc["tables"]), len(doc["chunks"]))
    for chunk in doc["chunks"]:
        print(chunk["index"], chunk["page"], chunk["heading"], len(chunk["text"]))
```

The paper is *Ragas: Automated Evaluation of Retrieval Augmented Generation* by Shahul Es and co-authors
([arXiv 2309.15217](https://arxiv.org/abs/2309.15217), CC BY 4.0): eight pages, two columns, four tables.

## Columns in reading order

I took every sentence of the paper in its reading order and looked for it in the Markdown, whole and unbroken:
**180 of 182 sentences are there word for word**. Words split at the end of a line are joined back, and a sentence that
continues in the next column or on the next page stays one sentence.

## Sections become headings, chunks know their section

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

Subsections such as "3.1" get the next level. Every chunk is labelled too: the first one, with
the abstract, by the title of the paper, the others by their section:

```text
index  page  heading                    characters
4      2     2 Related Work             1477
7      2     3 Evaluation Strategies    1469
14     5     5 Experiments              1493
```

That one field is useful right away: show the section next to an answer, search only in "Experiments", or leave the
bibliography out of the vector database:

```python
chunks = [c for c in doc["chunks"] if c["heading"] != "References"]
```

## Every chunk knows its page

`page` and `pageEnd` hold the pages where a chunk starts and ends, so an answer can point to the exact place in the PDF.
The record also has `pages`, one line per page: how the text was read and how many characters it gave. Here is a test
file with two text pages, a scan and a blank sheet:

```text
page 1  text   4235 characters
page 2  text   4851 characters
page 3  ocr    3842 characters
page 4  blank     0 characters
```

Each line also has a `status`, and scanned pages have `confidence` from 0 to 100. Text pages, scans and blank sheets each have their own mark, and a page with a picture and almost no text is named in `warnings`.
One look shows whether the whole document reached your index.

## Tables stay tables

Papers usually draw tables with a few horizontal rules. All four tables of this one came back both in the Markdown and
as rows of cells in `tables`. Table 1, exactly as returned:

```text
|  | Faith. | Ans. Rel. | Cont. Rel. |
| --- | --- | --- | --- |
| Ragas | 0.95 | 0.78 | 0.70 |
| GPT Score | 0.72 | 0.52 | 0.63 |
| GPT Ranking | 0.54 | 0.40 | 0.52 |
```

Every number matches the PDF.

A long table does not fit into one chunk, so it is split between rows, and **the header row is repeated in each chunk**:
the model always sees what the columns mean. I checked it on a table of 70 rows over two pages. With `chunkSize` 1500 it
became two chunks, both with the header, and no row was lost or doubled. For a table with very long column
names take a bigger `chunkSize`: the header is repeated when it takes up to half of a chunk. A reader asked about it, thank you.

## Check a document before it reaches your index

A page that was not read is hard to notice later: the model simply answers without it. So check the document at the door.
Name a word you know, a page for it if you like, and a word that must not appear:

```python
run = client.actor("ai_admin/document-to-markdown").call(run_input={
    "sources": [{"url": "https://arxiv.org/pdf/2309.15217"}],
    "chunkSize": 1500,
    "removeHeadersFooters": True,
    "expectedWords": ["Faithfulness", {"word": "WikiEval", "page": 5}],
    "absentWords": ["Copernicus"],
    "failOnProblems": True,    # the run ends as FAILED if a check does not pass
})
report = client.key_value_store(run.default_key_value_store_id).get_record("REPORT")["value"]
print("passed:", report["passed"], "- pages ok:", report["ok"], "of", report["pages"])
```

```text
passed: True - pages ok: 8 of 8
```

The second check matters as much as the first: it shows that nothing was added. When something is wrong, `problems` in the
same report names the file, the page and the reason, and the results stay saved.

## Your own library

Put as many links into `sources` as you need: arXiv links, share links from Google Drive and Dropbox ("Anyone with the
link"), scans, Word files. `pageRange` takes only the pages you want, for example `"1-8"` to skip the appendix. In n8n
or Make, call the Actor from the Apify node with the same input; for an AI agent,
`https://mcp.apify.com?tools=ai_admin/document-to-markdown` with your Apify token adds it as an MCP tool.

## Price

A page read from its text layer costs $0.0025 on the free plan and $0.0015-0.002 on paid plans; a run adds $0.001 with
the default memory. This eight-page paper is $0.021 on the free plan. Tables and chunks are included. A fair price,
with no hidden extras.

## Try it in two minutes

1. Open [Document to Markdown for AI](https://apify.com/ai_admin/document-to-markdown) and press **Try for free**.
2. Paste a link to a paper into **Document URLs**, set **RAG chunk size** and press **Start**.
3. Apify's free plan includes $5 of usage every month - enough for your own reading list.

Which papers would you put into your knowledge base first?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Document to Markdown for AI](https://ladomsoft.com.ua/product/apify-document-to-markdown/) has a page there, in Ukrainian.

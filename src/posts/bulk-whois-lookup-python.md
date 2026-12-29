title: Bulk WHOIS lookup in Python: a list of domains to a CSV with registrar, expiry and SSL
description: Put your domains into a text file and get a CSV: taken or free, registrar, dates, SSL certificate. Checked on 300 addresses against DNS, no wrong answers.
date: 2026-12-29
lang: en
slug: bulk-whois-lookup-python
---
One domain is easy to look up by hand. Fifty are not: each registry has its own server, its own wording and its own limit of
requests. Here is a script that takes a text file with domains and writes a CSV: taken or free, registrar, dates, certificate.

I ran it on 300 addresses, 240 popular sites and 60 names I made up: **no site was called free and no made-up name was called taken**.

> Disclosure: I built the tool used here, [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl)
> on Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The list

Save it as `domains.txt`. Full links are fine too, the tool takes the domain out of them:

```text
wikipedia.org
https://www.github.io/about
yahoo.co.jp
europa.eu
about.me
prozorro.gov.ua
expired.badssl.com
my-little-shop-2027.com
```

## The script

```python
import csv
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/domain-whois-dns-ssl").call(run_input={
    "domains": open("domains.txt").read().split(),
})
items = list(client.dataset(run.default_dataset_id).iterate_items())
state = {True: "taken", False: "free", None: "unknown"}

with open("domains.csv", "w", newline="", encoding="utf-8-sig") as f:
    table = csv.writer(f)
    table.writerow(["domain", "state", "registrar", "created", "expires", "certificate, days left"])
    for d in items:
        reg, ssl = d.get("registration") or {}, d.get("ssl") or {}
        days = ssl.get("daysLeft") if ssl.get("valid") else ssl.get("verifyError")
        table.writerow([d.get("domain", d["input"]), state[reg.get("registered")], reg.get("registrar"),
                        reg.get("createdDate"), reg.get("expiresDate"), days])
```

Install the library with `pip install apify-client`. The result, lines in the order the answers came:

```text
domain,state,registrar,created,expires,"certificate, days left"
my-little-shop-2027.com,free,,,,
github.io,taken,MarkMonitor Inc.,2013-03-08,2027-03-08,59
about.me,taken,"NameCheap, Inc.",2008-04-29,2034-04-29,58
wikipedia.org,taken,MarkMonitor Inc.,2001-01-13,2028-01-13,64
europa.eu,taken,ClearMedia NV,,,59
prozorro.gov.ua,taken,,2015-11-10,2027-11-10,39
yahoo.co.jp,taken,,2019-09-27,2027-09-30,54
expired.badssl.com,taken,MarkMonitor Inc.,2015-04-07,2027-04-07,certificate has expired
```

The last line is a public test site whose certificate expired on purpose. An empty date means that the registry does not
publish it: `.eu`, for example, never shows when a domain ends.

## Taken, free or unknown

Many lookup scripts have two answers, and that is where they go wrong: a registry that says "too many requests" looks like
a taken domain. Here there is a third one. If the registry gave no clear answer, `registered` is `null`, and `warnings` says why.

Before you buy a name or let one go, compare the answer with a second source. This part asks DNS and prints only what does not fit:

```python
import json, urllib.request

def in_dns(name):
    url = f"https://dns.google/resolve?type=NS&name={name}"
    return bool(json.load(urllib.request.urlopen(url)).get("Answer"))

for d in items:
    reg = (d.get("registration") or {}).get("registered")
    name = d.get("registrableDomain", d.get("domain"))
    if name and reg is False and in_dns(name):
        print("look again:", name)
    if reg is None:
        print("not known:", d["input"], d.get("warnings"))
```

For the list above it prints nothing.

## 300 addresses in one run

| Check | Result |
|---|---|
| Popular sites found as taken | **236 of 240** |
| Marked as unknown, with the reason | 4, in `.ao`, `.cy`, `.gr` and `.vn` |
| Made-up names found as free, in 20 zones | **60 of 60** |
| Sites called free, or made-up names called taken | **0** |
| Certificates read | 195, of them 10 not trusted, each with the reason |
| Time | 2 minutes 46 seconds |

The sites are a random sample from the first 20,000 of the public Tranco list. In the four zones of the second line the
registries have no public service for programs; DNS and the certificate are still checked there.

The run was worth it for the details: 11 certificates had less than 30 days left, and so did 5 domains.

## What else is in each record

- **DNS:** A, MX, NS, TXT and more, with SPF and DMARC as separate fields, so you see which domains are ready to send mail.
- **Days left** for the domain and for the certificate, handy for a daily check:
  [a script that reports only what needs attention](/domain-and-ssl-expiry-check-python/).
- **Status codes, nameservers, DNSSEC** and the abuse e-mail of the registrar, where the registry gives them.

## Price

One domain costs $0.0035 on the free plan and $0.0025-0.003 on paid plans, a run adds $0.0005. Registration, DNS and
certificate are one price. The eight addresses above are $0.0285. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl) and press **Try for free**.
2. Paste your list into **Domains** and press **Start**. The table can be downloaded as CSV or Excel.
3. Apify's free plan includes $5 of usage every month.

How do you keep track of your domains now: a spreadsheet, a calendar or the registrar's e-mails?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Domain WHOIS, DNS & SSL Checker](https://ladomsoft.com.ua/product/apify-domain-whois-dns-ssl/) has a page there, and there is [a short guide without code](https://ladomsoft.com.ua/perevirka-domeniv-sertyfikativ-mahazynu/), both in Ukrainian.

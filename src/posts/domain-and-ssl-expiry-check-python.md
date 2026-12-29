title: Check domain and SSL expiry for all your sites in Python - WHOIS, DNS and certificate in one call
description: A short Python script that reports expiring domains, broken certificates and free names in one run. Real output for four addresses, a daily schedule and the price.
date: 2026-12-24
lang: en
slug: domain-and-ssl-expiry-check-python
pair: perevirka-domeniv-sertyfikativ-mahazynu
---
A site can go offline over a detail: a domain nobody renewed or a certificate that expired on a weekend. This script
checks all your addresses in one run and prints the ones that need attention. The run below is from 24 December 2026.

> Disclosure: I built the tool used here, [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl)
> on Apify. Its source code is open: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

## The script

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/domain-whois-dns-ssl").call(run_input={
    "domains": ["wikipedia.org", "prozorro.gov.ua", "expired.badssl.com",
                "my-little-shop-2027.com"],
})
for d in client.dataset(run.default_dataset_id).iterate_items():
    reg, ssl = d["registration"], d.get("ssl") or {}
    if not reg["registered"]:
        print(d["domain"], "- free to register")
        continue
    if (reg.get("daysUntilExpiry") or 999) < 30:
        print(d["domain"], "- renew the domain by", reg["expiresDate"])
    if not ssl.get("valid"):
        print(d["domain"], "- certificate:", ssl.get("verifyError"))
    elif ssl["daysLeft"] < 14:
        print(d["domain"], "- certificate valid until", ssl["validTo"])
```

```text
my-little-shop-2027.com - free to register
expired.badssl.com - certificate: certificate has expired
```

Two well-known sites are fine, so the script stays quiet about them. The third is a public test site with a deliberately
expired certificate, and the fourth is a name I made up.

## What each record holds

| Address | Domain valid until | Certificate | E-mail |
|---|---|---|---|
| wikipedia.org | 2028-01-13, 385 days | valid, 68 days left | MX, SPF, DMARC |
| prozorro.gov.ua | 2027-11-10, 321 days | valid, 44 days left | MX, SPF, DMARC |
| expired.badssl.com | 2027-04-07, 104 days | `certificate has expired` | no records |
| my-little-shop-2027.com | free | - | - |

Registration comes from RDAP, with WHOIS as the fallback. For a subdomain you get the registration of its parent
domain, named in `registrableDomain`. SPF and DMARC are separate fields, so you can see at a glance which domains are
ready to send mail.

A long list of domains to go through once? [Bulk WHOIS lookup: a text file in, a CSV out](/bulk-whois-lookup-python/).

## Run it every morning

Save the input as a Task in Apify and add a Schedule. In n8n or Make, call the Actor from the Apify node with the same
input and send the lines to your chat. For an AI agent, `https://mcp.apify.com?tools=ai_admin/domain-whois-dns-ssl`
with your Apify token adds it as an MCP tool.

## Price

One domain costs $0.0035 on the free plan and $0.0025-0.003 on paid plans; a run adds $0.0005. Registration, DNS and
certificate are one price. These four addresses are $0.0145. A fair price, with no hidden extras.

## Try it in two minutes

1. Open [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl) and press **Try for free**.
2. Put your addresses into **Domains** and press **Start**.
3. Apify's free plan includes $5 of usage every month.

How many domains do you look after, counting the old ones?

**About the author.** I am a developer from Ukraine, and I build this tool myself. I also run [LadomSoft](https://ladomsoft.com.ua/), my own app store: [Domain WHOIS, DNS & SSL Checker](https://ladomsoft.com.ua/product/apify-domain-whois-dns-ssl/) has a page there, in Ukrainian.

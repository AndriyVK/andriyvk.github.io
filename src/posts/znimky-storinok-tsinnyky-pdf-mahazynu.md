title: Знімки сторінок і цінники магазину - PDF і PNG через API
description: Як зберегти сторінку магазину в PDF для архіву, побачити її на екрані телефона й надрукувати цінники з власного HTML. Справжні запуски, код і ціна.
date: 2026-12-24
lang: uk
slug: znimky-storinok-tsinnyky-pdf-mahazynu
---
Умови акції варто зберегти такими, якими їх бачив покупець. Нову сторінку - перевірити на екрані телефона. А цінники -
надрукувати з даних магазину. Тут усі три задачі розвʼязує один інструмент. Запуски нижче зроблено 24 грудня 2026 року;
товари й ціни на цінниках вигадано.

> Розкриття: інструмент, який тут використано, [Website Screenshot & URL/HTML to PDF](https://apify.com/ai_admin/website-screenshot)
> на Apify, зробив я. Код відкритий: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Website Screenshot & URL/HTML to PDF](https://apify.com/ai_admin/website-screenshot), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть адресу сторінки у полі **URLs** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Три задачі - один код

```python
import urllib.request
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")

def capture(name, **run_input):
    run = client.actor("ai_admin/website-screenshot").call(run_input=run_input)
    item = next(client.dataset(run.default_dataset_id).iterate_items())
    urllib.request.urlretrieve(item["fileUrl"], name)
    print(name, "готово")

page = [{"url": "https://andriyvk.github.io/uk/skan-prais-lysta-v-tablytsiu/"}]

# 1. Сторінка в PDF для архіву
capture("storinka.pdf", urls=page, format="pdf")

# 2. Перший екран на телефоні
capture("telefon.png", urls=page, format="png", device="mobile", fullPage=False)

# 3. Цінники з власного HTML
items = [("Пряжа бавовна, синя", "YA-1002", "68,50"), ("Пряжа меринос, сіра", "YA-1015", "214,00"),
         ("Гудзик дерев'яний", "BT-3107", "3,20"), ("Стрічка атласна", "RB-5010", "6,40")]
tags = "".join(f"<div><h1>{n}</h1>{c}<p>{p} грн</p></div>" for n, c, p in items)
style = ("body{font-family:Arial} div{border:2px solid #234;border-radius:14px;padding:18px;margin-bottom:14px}"
         "h1{font-size:24px;margin:0 0 6px} p{font-size:40px;font-weight:700;color:#1b6b4d;margin:8px 0 0}")
capture("tsinnyky.pdf", urls=[], html=f"<style>{style}</style>{tags}", format="pdf", pdfFormat="A5")
```

```text
storinka.pdf готово
telefon.png готово
tsinnyky.pdf готово
```

![Сторінка в PDF, перший екран на телефоні й аркуш із чотирма цінниками](/assets/img/page-pdf-mobile-price-tags.jpg)

## Корисні налаштування

- **Device** - компʼютер, ноутбук, планшет або телефон зі справжньою щільністю екрана.
- **Full page** - уся сторінка до самого низу або перший екран.
- **Element (CSS selector)** - знімок однієї частини, наприклад `#pricing`.
- **Hide cookie banners** - прибирає спливні вікна про cookie; вже ввімкнено.
- **PDF paper size** - A4, A5, A3, Letter або Legal; для цінників зручний A5.

Щоб архів поповнювався сам, збережіть запуск в Apify як задачу (Task) і додайте розклад (Schedule).

## Ціна

Один знімок або PDF - $0,005 на безкоштовному плані й від $0,004 на платних, запуск додає $0,005 зі стандартною памʼяттю. Багато сторінок в одному запуску - одна плата
за запуск. Справедлива ціна, без прихованих доплат.

## Спробувати за дві хвилини

1. Відкрийте [Website Screenshot & URL/HTML to PDF](https://apify.com/ai_admin/website-screenshot) і натисніть **Try for free**.
2. Вставте адресу сторінки магазину або HTML цінника.
3. Натисніть **Start** і відкрийте вкладку **Output**; щоб копії накопичувалися самі, додайте розклад (Schedule).

Безкоштовний план Apify містить $5 щомісяця, цього досить, щоб перевірити на своїх даних.

Яку сторінку свого магазину ви зберегли б першою?

Потрібні цінники для полиці без коду? Покроково, для власника магазину: [цінники для друку й копії сторінок сайту в PDF](https://ladomsoft.com.ua/znimky-storinok-tsinnyky-pdf-mahazynu/).

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Website Screenshot & URL/HTML to PDF українською](https://ladomsoft.com.ua/product/apify-website-screenshot/), а поруч - плагіни для інтернет-магазинів.

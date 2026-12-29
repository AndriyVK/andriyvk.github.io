title: Домен, сертифікат і пошта магазину - перевірка всіх адрес одним запуском
description: Як одним запуском дізнатися, коли спливають домени й сертифікати магазину та чи налаштовано пошту. Справжній запуск на чотирьох адресах, код для щоденного нагляду й ціна.
date: 2026-12-24
lang: uk
slug: perevirka-domeniv-sertyfikativ-mahazynu
pair: domain-and-ssl-expiry-check-python
---
Магазин може зникнути з інтернету через дрібницю: забули продовжити домен або сплив сертифікат. Тут усі ваші адреси
перевіряються одним запуском: строк домену, сертифікат і поштові записи. Запуск нижче зроблено 24 грудня 2026 року.

> Розкриття: інструмент, який тут використано, [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl)
> на Apify, зробив я. Код відкритий: [AndriyVK/-apify-document-tools](https://github.com/AndriyVK/-apify-document-tools).

**Як запустити:** відкрийте [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl), натисніть **Try for free**, увійдіть або
зареєструйтеся, вкажіть свої домени у полі **Domains** і натисніть **Start**. Результат - на вкладці **Output**.
Інтерфейс Apify англійський, тому назви кнопок тут такі, як на екрані.

## Чотири адреси - чотири різні відповіді

Для прикладу я взяв два відомі сайти, тестовий сайт із навмисно простроченим сертифікатом і вигадану назву магазину.

| Адреса | Домен діє до | Сертифікат | Пошта |
|---|---|---|---|
| wikipedia.org | 13.01.2028, ще 385 днів | дійсний, ще 68 днів | MX, SPF і DMARC є |
| prozorro.gov.ua | 10.11.2027, ще 321 день | дійсний, ще 44 дні | MX, SPF і DMARC є |
| expired.badssl.com | 07.04.2027, ще 104 дні | **прострочений**: `certificate has expired` | записів немає |
| moia-kramnytsia-2027.com.ua | **не зареєстрований** | - | - |

Останній рядок теж корисний: так видно, чи вільна назва для нового магазину.

## Щоденний нагляд: що потребує уваги

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("ai_admin/domain-whois-dns-ssl").call(run_input={
    "domains": ["wikipedia.org", "prozorro.gov.ua", "expired.badssl.com",
                "moia-kramnytsia-2027.com.ua"],
})
for d in client.dataset(run.default_dataset_id).iterate_items():
    reg, ssl = d["registration"], d.get("ssl") or {}
    if not reg["registered"]:
        print(d["domain"], "- домен вільний")
        continue
    if (reg.get("daysUntilExpiry") or 999) < 30:
        print(d["domain"], "- продовжте домен до", reg["expiresDate"])
    if not ssl.get("valid"):
        print(d["domain"], "- сертифікат:", ssl.get("verifyError"))
    elif ssl["daysLeft"] < 14:
        print(d["domain"], "- сертифікат діє до", ssl["validTo"])
```

Для цих чотирьох адрес код виводить:

```text
expired.badssl.com - сертифікат: certificate has expired
moia-kramnytsia-2027.com.ua - домен вільний
```

Щоб перевірка йшла сама, збережіть її в Apify як задачу (Task) і додайте розклад (Schedule), наприклад щоранку.

## Навіщо магазину поштові записи

MX показує, куди приходять листи. SPF і DMARC підказують поштовим сервісам, що лист про замовлення справді від вас.
У відповіді вони вже окремими полями `SPF` і `DMARC`.

## Ціна

Один домен - $0,0035 на безкоштовному плані й $0,0025-0,003 на платних, запуск додає $0,0005. Реєстрація, DNS і
сертифікат входять в одну ціну. Чотири адреси з прикладу - $0,0145. Справедлива ціна, без прихованих доплат.

## Спробувати за дві хвилини

1. Відкрийте [Domain WHOIS, DNS & SSL Checker](https://apify.com/ai_admin/domain-whois-dns-ssl) і натисніть **Try for free**.
2. Впишіть адресу магазину, а з нею домен пошти й старі домени.
3. Натисніть **Start** і відкрийте вкладку **Output**; щоб перевірка йшла щодня сама, додайте розклад (Schedule).

Безкоштовний план Apify містить $5 щомісяця, цього досить, щоб перевірити на своїх даних.

Скільки адрес у вашого магазину, якщо порахувати пошту, блог і старі домени?

Маєте довгий список доменів? [Скрипт, що робить із нього таблицю CSV](/bulk-whois-lookup-python/), англійською.

Не пишете кодом? [Строки домену й сертифіката всіх ваших сайтів в одній таблиці](https://ladomsoft.com.ua/perevirka-domeniv-sertyfikativ-mahazynu/) - те саме для власника магазину.

**Про автора.** Я розробник з України, цей інструмент роблю сам. Ще в мене є магазин застосунків [LadomSoft](https://ladomsoft.com.ua/): там є [сторінка Domain WHOIS, DNS & SSL Checker українською](https://ladomsoft.com.ua/product/apify-domain-whois-dns-ssl/), а поруч - плагіни для інтернет-магазинів.

\# Документация: интеграция с CRM (Битрикс24 REST API)



\## Общие сведения

Модуль `crm\_client.py` передаёт расчётные параметры заказа (обработка матрицы)

в CRM через REST API. Адрес вебхука хранится в `config.json`

(ключ `crm\_webhook\_url`). Все запросы — POST в формате JSON.



\## Методы API

| Метод | Назначение | Поля запроса |

|---|---|---|

| crm.contact.list | поиск контакта по телефону (защита от дубликатов) | filter: {PHONE}, select |

| crm.contact.add | создание контакта | fields: NAME, LAST\_NAME, PHONE |

| crm.deal.add | создание сделки с параметрами расчёта | fields: TITLE, OPPORTUNITY, CURRENCY\_ID, CONTACT\_ID, COMMENTS |



\## Структура JSON-запроса (создание сделки)

```json

{

&#x20; "fields": {

&#x20;   "TITLE": "Расчёт матрицы 2x2",

&#x20;   "OPPORTUNITY": 990,

&#x20;   "CURRENCY\_ID": "RUB",

&#x20;   "CONTACT\_ID": 1,

&#x20;   "COMMENTS": "{\\"rows\\": 2, \\"cols\\": 2, \\"determinant\\": -2, ...}"

&#x20; }

}


# crm_client.py — Интеграционный модуль (адаптер) с CRM (Вариант 1: обработка матриц)
import json
import logging
import os
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from expert_system import prepare_facts, run_expert_system

# Логирование обмена (Уровень 2)
logging.basicConfig(
    filename='crm_sync.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    encoding='utf-8'
)

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

def load_config(path: str = 'config.json') -> str:
    """Загружает URL вебхука CRM из файла конфигурации."""
    with open(os.path.join(PROJECT_ROOT, path), encoding='utf-8') as f:
        return json.load(f)['crm_webhook_url'].rstrip('/')

def call_crm_method(webhook_url: str, method: str, payload: dict) -> dict | None:
    """Отправляет POST-запрос к методу REST API CRM с обработкой ошибок."""
    url = f"{webhook_url.rstrip('/')}/{method}.json"
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        logging.info('Успешный вызов %s: %s', method, result)
        return result
    except requests.exceptions.RequestException as err:
        logging.error('Ошибка при обращении к CRM (%s): %s', method, err)
        print(f'[Ошибка соединения с CRM]: {err}')
        return None

def find_contact_by_phone(webhook_url: str, phone: str) -> dict | None:
    """Проверка на дубликат: поиск контакта по телефону (Уровень 2)."""
    payload = {'filter': {'PHONE': phone}, 'select': ['ID', 'NAME', 'LAST_NAME']}
    result = call_crm_method(webhook_url, 'crm.contact.list', payload)
    if result is None:
        return None
    contacts = result.get('result', [])
    return contacts[0] if contacts else None

def load_project_data() -> dict | None:
    """Читает данные проекта ЛР5 из хранилища (data_input.json)."""
    for path in (os.path.join(PROJECT_ROOT, 'src', 'data_input.json'),
                 os.path.join(PROJECT_ROOT, 'data_input.json')):
        if os.path.exists(path):
            with open(path, encoding='utf-8') as f:
                return json.load(f)
    return None

def matrix_params(data: dict) -> dict:
    """Готовит расчётные параметры заказа из данных проекта."""
    matrix, n, m = data['matrix'], data['n'], data['m']
    params = {'rows': n, 'cols': m, 'elements': n * m,
              'zeros': sum(1 for row in matrix for x in row if x == 0)}
    if n == m and n == 2:   # определитель для маленькой квадратной матрицы
        params['determinant'] = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
    facts = prepare_facts(data)
    params['recommendation'] = run_expert_system(facts)[0]
    return params

def create_contact_and_deal(webhook_url: str, client: dict, data: dict | None):
    """Операция 1: поиск/создание контакта. Операция 2: сделка с параметрами расчёта."""
    # --- Операция 1: контакт (с защитой от дубликатов) ---
    existing = find_contact_by_phone(webhook_url, client['phone'])
    if existing:
        contact_id = existing['ID']
        print(f'Контакт уже существует: ID={contact_id}. Дубликат не создаём.')
    else:
        contact_data = {'fields': {
            'NAME': client['name'],
            'LAST_NAME': client['last_name'],
            'PHONE': [{'VALUE': client['phone'], 'VALUE_TYPE': 'WORK'}]
        }}
        contact_res = call_crm_method(webhook_url, 'crm.contact.add', contact_data)
        if not contact_res:
            return
        contact_id = contact_res.get('result')
        print(f'Контакт создан в CRM. ID контакта: {contact_id}')

    # --- Операция 2: сделка с расчётными параметрами ---
    if data is None:
        print('[Ошибка] Нет данных проекта (data_input.json).')
        return
    params = matrix_params(data)
    deal_data = {'fields': {
        'TITLE': f"Расчёт матрицы {params['rows']}x{params['cols']}",
        'OPPORTUNITY': 990,
        'CURRENCY_ID': 'RUB',
        'CONTACT_ID': contact_id,
        'COMMENTS': json.dumps(params, ensure_ascii=False, indent=2)
}}
    deal_res = call_crm_method(webhook_url, 'crm.deal.add', deal_data)
    if deal_res:
        print(f"Сделка с параметрами расчёта создана! ID сделки: {deal_res.get('result')}")

if __name__ == '__main__':
    CRM_URL = load_config()
    name = input('Имя клиента [Анна]: ').strip() or 'Анна'
    last_name = input('Фамилия клиента [Смирнова]: ').strip() or 'Смирнова'
    phone = input('Телефон клиента [+79001112233]: ').strip() or '+79001112233'
    create_contact_and_deal(CRM_URL,
                            {'name': name, 'last_name': last_name, 'phone': phone},
                            load_project_data())
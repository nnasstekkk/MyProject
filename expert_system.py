# expert_system.py — Продукционная ЭС (Уровень 3)
# База знаний хранится в rules.json; правила можно добавлять из меню.
import json
import os

RULES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rules.json')

OPERATORS = {
    '==': lambda a, b: a == b,
    '!=': lambda a, b: a != b,
    '<': lambda a, b: a < b,
    '<=': lambda a, b: a <= b,
    '>': lambda a, b: a > b,
    '>=': lambda a, b: a >= b,
}

FACT_FIELDS = ['rows', 'cols', 'total', 'is_square', 'has_float', 'zeros', 'zero_ratio']

def prepare_facts(data: dict) -> dict:
    """Строит рабочую память из записи проекта: {'n','m','matrix'}."""
    matrix = data['matrix']
    zeros = sum(1 for row in matrix for x in row if x == 0)
    return {
        'rows': data['n'],
        'cols': data['m'],
        'total': data['n'] * data['m'],
        'is_square': data['n'] == data['m'],
        'has_float': any(x != int(x) for row in matrix for x in row),
        'zeros': zeros,
        'zero_ratio': zeros / max(1, data['n'] * data['m']),
    }

def default_rules() -> list:
    """Начальная база знаний (8 правил из пункта 12)."""
    return [
        {'id': 1, 'text': 'матрица квадратная',
         'conditions': [{'field': 'is_square', 'op': '==', 'value': True}]},
        {'id': 2, 'text': 'ОБРАБОТКА ПОЭЛЕМЕНТНО: матрица прямоугольная, методы '
         'для квадратных (определитель, Гаусс) неприменимы',
         'conditions': [{'field': 'is_square', 'op': '==', 'value': False}]},
        {'id': 3, 'text': 'хранение в формате float (есть дробные элементы)',
         'conditions': [{'field': 'has_float', 'op': '==', 'value': True}]},
        {'id': 4, 'text': 'ПРЯМЫЕ ФОРМУЛЫ: определитель по правилу Саррюса (3x3) '
         'или разложением по строке',
         'conditions': [{'field': 'is_square', 'op': '==', 'value': True},
                        {'field': 'rows', 'op': '<=', 'value': 3}]},
        {'id': 5, 'text': 'МЕТОД ГАУССА: приведение к ступенчатому виду',
         'conditions': [{'field': 'is_square', 'op': '==', 'value': True},
                        {'field': 'rows', 'op': '>', 'value': 3}]},
        {'id': 6, 'text': 'ВЕКТОРИЗАЦИЯ (numpy): элементов больше 10000',
         'conditions': [{'field': 'total', 'op': '>', 'value': 10000}]},
        {'id': 7, 'text': 'РАЗРЕЖЕННОЕ ХРАНЕНИЕ: нулей больше половины — '
         'словарь "индекс: значение"',
         'conditions': [{'field': 'zero_ratio', 'op': '>', 'value': 0.5}]},
        {'id': 8, 'text': 'СТАНДАРТНАЯ ОБРАБОТКА: обычные циклы по строкам и столбцам',
         'conditions': []},  # пустое условие = всегда выполняется (fallback)
    ]

def load_rules(path: str = RULES_FILE) -> list:
    """Читает базу знаний из файла; если файла нет — создаёт со стандартными правилами."""
    if not os.path.exists(path):
        rules = default_rules()
        save_rules(rules, path)
        print(f'[expert_system] Создан файл базы знаний: {path}')
        return rules
    with open(path, encoding='utf-8') as f:
        return json.load(f)['rules']

def save_rules(rules: list, path: str = RULES_FILE) -> None:
    with open(path, 'w', encoding='utf-8') as f:
        json.dump({'rules': rules}, f, ensure_ascii=False, indent=2)

def add_rule(path: str = RULES_FILE) -> None:
    """Добавляет новое правило в rules.json без правки исходного кода."""
    print('Доступные поля фактов:', ', '.join(FACT_FIELDS))
    field = input('Поле (ЕСЛИ): ').strip()
    if field not in FACT_FIELDS:
        print(f'Ошибка: поле "{field}" не входит в список фактов.')
        return
    op = input('Оператор (==, !=, <, <=, >, >=): ').strip()
    if op not in OPERATORS:
        print('Ошибка: неизвестный оператор.')
        return
    raw = input('Значение (число или true/false): ').strip()
    if raw.lower() == 'true':
        value = True
    elif raw.lower() == 'false':
        value = False
    else:
        try:
            value = float(raw) if '.' in raw else int(raw)
        except ValueError:
            print('Ошибка: значение должно быть числом или true/false.')
            return
    text = input('Вывод (ТО): ').strip()
    rules = load_rules(path)
    new_id = max((r['id'] for r in rules), default=0) + 1
    rules.append({'id': new_id, 'text': text,
                  'conditions': [{'field': field, 'op': op, 'value': value}]})
    save_rules(rules, path)
    print(f'[expert_system] Правило {new_id} добавлено в {path}')

def run_expert_system(facts: dict, rules: list = None) -> tuple[list, list]:
    """Механизм прямого вывода по базе знаний из rules.json.
    Возвращает рекомендации и список сработавших правил (объяснение)."""
    if rules is None:
        rules = load_rules()
    recommendations, applied_rules = [], []
    for rule in rules:
        if all(OPERATORS[c['op']](facts.get(c['field']), c['value'])
               for c in rule['conditions']):
            recommendations.append(rule['text'])
            applied_rules.append(f"Правило {rule['id']}: {rule['text']}")
    return recommendations, applied_rules

if __name__ == '__main__':
    print('=== Экспертная система: выбор метода обработки матрицы ===')
    n = int(input('Число строк n: '))
    m = int(input('Число столбцов m: '))
    print(f'Введите матрицу построчно ({n} строк по {m} чисел через пробел), '
          f'или "авто" для нулевой матрицы:')
    first = input()
    if first.strip().lower() == 'авто':
        matrix = [[0.0] * m for _ in range(n)]
    else:
        matrix = [[float(x) for x in first.split()]]
        for _ in range(n - 1):
            matrix.append([float(x) for x in input().split()])

    facts = prepare_facts({'n': n, 'm': m, 'matrix': matrix})
    result, explanation = run_expert_system(facts)
    print('\n--- Рекомендация системы ---')
    for item in result:
        print('->', item)
    print('\n--- Объяснение вывода (цепочка правил) ---')
    for step in explanation:
        print('*', step)
    input('\nНажмите Enter, чтобы выйти...')
# expert_system.py — Продукционная экспертная система
# Вариант 1: Обработка матриц. Задача — выбор метода обработки
# матрицы по её размеру и типу элементов.

def analyze_matrix(matrix: list[list[str]]) -> dict:
    """Заполняет рабочую память фактами о матрице."""
    has_float = any('.' in x for row in matrix for x in row)
    zeros = sum(1 for row in matrix for x in row if float(x) == 0)
    return {
        'rows': len(matrix),
        'cols': len(matrix[0]),
        'has_float': has_float,
        'zeros': zeros,
    }

def run_expert_system(facts: dict) -> tuple[list[str], list[str]]:
    """Механизм прямого вывода: проверяет факты по правилам базы знаний.
    Возвращает рекомендации и список сработавших правил (объяснение)."""
    recommendations = []
    applied_rules = []
    n, m = facts['rows'], facts['cols']
    total = n * m

    # Правило 1: тип матрицы по размерности
    if n == m:
        applied_rules.append('Правило 1: n == m -> матрица квадратная')
    else:
        recommendations.append(
            'ОБРАБОТКА ПОЭЛЕМЕНТНО: матрица прямоугольная, методами для '
            'квадратных (определитель, Гаусс) воспользоваться нельзя')
        applied_rules.append('Правило 1: n != m -> матрица прямоугольная')

    # Правило 2: тип элементов -> способ хранения
    if facts['has_float']:
        applied_rules.append('Правило 2: есть дробные элементы -> хранение в float')
    else:
        applied_rules.append('Правило 2: все элементы целые -> хранение в int, экономия памяти')

    # Правило 3: выбор метода для квадратной матрицы
    if n == m and n <= 3:
        recommendations.append(
            'ПРЯМЫЕ ФОРМУЛЫ: небольшой размер — определитель по правилу '
            'Саррюса (3x3) или разложением по строке')
        applied_rules.append('Правило 3: квадратная И n <= 3 -> прямые формулы')

    if n == m and n > 3:
        recommendations.append(
            'МЕТОД ГАУССА: большой размер — приведение к ступенчатому виду '
            'исключением переменных')
        applied_rules.append('Правило 3: квадратная И n > 3 -> метод Гаусса')

    # Правило 4: большая матрица -> векторизация
    if total > 10000:
        recommendations.append(
            'ВЕКТОРИЗАЦИЯ (numpy): элементов больше 10000 — вложенные циклы '
            'будут медленными, используйте операции над массивами')
        applied_rules.append('Правило 4: n * m > 10000 -> векторизованные вычисления')

    # Правило 5: разреженная матрица
    if facts['zeros'] > total / 2:
        recommendations.append(
            'РАЗРЕЖЕННОЕ ХРАНЕНИЕ: нулей больше половины — храните только '
            'ненулевые элементы (словарь "индекс: значение")')
        applied_rules.append('Правило 5: нулей больше половины -> разреженное хранение')

    # Правило 6: ничего особенного не найдено
    if not recommendations:
        recommendations.append(
            'СТАНДАРТНАЯ ОБРАБОТКА: обычные циклы по строкам и столбцам')
        applied_rules.append('Правило 6: особых условий не выявлено -> стандартная обработка')

    return recommendations, applied_rules

if __name__ == '__main__':
    print('=== Экспертная система: выбор метода обработки матрицы ===')
    n = int(input('Число строк n: '))
    m = int(input('Число столбцов m: '))
    print(f'Введите матрицу построчно ({n} строк по {m} чисел через пробел):')
    first = input()
    if first.strip().lower() == 'авто':
        # Режим автогенерации для теста больших матриц
        matrix = [['0'] * m for _ in range(n)]
        print(f'Матрица {n}x{m} сгенерирована автоматически (все элементы 0)')
    else:
        matrix = [first.split()] + [input().split() for _ in range(n - 1)]

    facts = analyze_matrix(matrix)
    result, explanation = run_expert_system(facts)

    print('\n--- Рекомендация системы ---')
    for item in result:
        print('->', item)
    print('\n--- Объяснение вывода (цепочка правил) ---')
    for step in explanation:
        print('*', step)

    input('\nНажмите Enter, чтобы выйти...')
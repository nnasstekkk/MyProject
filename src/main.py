import sys
import os

# Добавляем корень проекта в пути поиска модулей,
# чтобы src/main.py мог импортировать expert_system.py из корня
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.input_module import input_matrix
from modules.process_module import process_matrix
from modules.output_module import output_matrix
from expert_system import run_expert_system

def build_facts(data: dict) -> dict:
    """Формирует рабочую память ЭС из реальных данных проекта ЛР5."""
    matrix = data['matrix']
    return {
        'rows': data['n'],
        'cols': data['m'],
        'has_float': any(x != int(x) for row in matrix for x in row),
        'zeros': sum(1 for row in matrix for x in row if x == 0),
    }

def run_expert_recommendation(data):
    """Блок экспертной системы (ЛР6): анализ матрицы из проекта."""
    facts = build_facts(data)
    result, explanation = run_expert_system(facts)
    print('\n--- Рекомендация ЭС ---')
    for item in result:
        print('->', item)
    print('--- Объяснение вывода ---')
    for step in explanation:
        print('*', step)

def main():
    print("=== ЗАПУСК ИНТЕГРИРОВАННОЙ СИСТЕМЫ ===")
    data = input_matrix()      # реальные данные проекта: {'n','m','matrix'}
    process_matrix()
    output_matrix()

    # Интеграция ЭС с данными проекта (Уровень 2, пункт 17)
    if data.get('matrix'):
        answer = input('\nПоказать рекомендацию экспертной системы? (да/нет): ')
        if answer.strip().lower() in ('да', 'yes', 'y'):
            run_expert_recommendation(data)
    input("\nНажмите Enter, чтобы выйти")
    print("\n=== РАБОТА ЗАВЕРШЕНА ===")
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f'\nОШИБКА: {type(e).__name__}: {e}')
        input('\nНажмите Enter, чтобы выйти...')
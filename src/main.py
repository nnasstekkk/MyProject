import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.input_module import input_matrix
from modules.process_module import process_matrix
from modules.output_module import output_matrix
from expert_system import prepare_facts, run_expert_system, add_rule

def main():
    print("=== ЗАПУСК ИНТЕГРИРОВАННОЙ СИСТЕМЫ ===")
    data = input_matrix()
    process_matrix()
    output_matrix()

    while True:
        choice = input('\n1 — рекомендация ЭС, 2 — добавить правило, 3 — выйти: ').strip()
        if choice == '1':
            facts = prepare_facts(data)
            result, explanation = run_expert_system(facts)
            print('--- Рекомендация ЭС ---')
            for item in result:
                print('->', item)
            print('--- Объяснение вывода ---')
            for step in explanation:
                print('*', step)
        elif choice == '2':
            add_rule()   # новое правило пишется в rules.json
        elif choice == '3':
            break
    print("\n=== РАБОТА ЗАВЕРШЕНА ===")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f'\nОШИБКА: {type(e).__name__}: {e}')
        input('\nНажмите Enter, чтобы выйти...')
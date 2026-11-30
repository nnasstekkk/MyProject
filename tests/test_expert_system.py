import sys
from pathlib import Path

# Добавляем корень проекта в пути, чтобы импортировать expert_system
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from expert_system import prepare_facts, run_expert_system, load_rules, default_rules

def make(n, m, values=None):
    """Вспомогательная матрица; по умолчанию — нули."""
    if values is None:
        return {'n': n, 'm': m, 'matrix': [[0] * m for _ in range(n)]}
    return {'n': n, 'm': m, 'matrix': [list(row) for row in values]}

def test_square_small_direct_formulas():
    facts = prepare_facts(make(3, 3, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]))
    result, applied = run_expert_system(facts)
    assert any('ПРЯМЫЕ ФОРМУЛЫ' in r for r in result)
    assert any('Правило 4' in a for a in applied)

def test_square_large_gauss():
    facts = prepare_facts(make(5, 5, [[1] * 5 for _ in range(5)]))
    result, _ = run_expert_system(facts)
    assert any('ГАУССА' in r for r in result)

def test_rectangular_elementwise():
    facts = prepare_facts(make(4, 6, [[1] * 6 for _ in range(4)]))
    result, _ = run_expert_system(facts)
    assert any('ПОЭЛЕМЕНТНО' in r for r in result)
    assert not any('ГАУССА' in r for r in result)

def test_float_storage():
    facts = prepare_facts(make(2, 3, [[0.5, 1.5, 2], [1, 0, 3.5]]))
    result, applied = run_expert_system(facts)
    assert any('float' in r for r in result)
    assert not any('int' in r for r in result)

def test_sparse_and_vectorization():
    facts = prepare_facts(make(101, 101))   # 101x101 нулей
    result, _ = run_expert_system(facts)
    assert any('РАЗРЕЖЕННОЕ' in r for r in result)
    assert any('ВЕКТОРИЗАЦИЯ' in r for r in result)
    assert any('ГАУССА' in r for r in result)

def test_user_added_rule():
    """Правило, добавленное пользователем в файл, реально срабатывает."""
    import tempfile, os
    rules = default_rules()
    rules.append({'id': 99, 'text': 'ТЕСТОВОЕ ПРАВИЛО',
                  'conditions': [{'field': 'rows', 'op': '==', 'value': 7}]})
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False,
                                     encoding='utf-8') as f:
        import json
        json.dump({'rules': rules}, f, ensure_ascii=False)
        path = f.name
    try:
        facts = prepare_facts(make(7, 7, [[1] * 7 for _ in range(7)]))
        result, _ = run_expert_system(facts, load_rules(path))
        assert any('ТЕСТОВОЕ ПРАВИЛО' in r for r in result)
    finally:
        os.remove(path)
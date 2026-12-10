from nicegui import ui
from sklearn.linear_model import LinearRegression
from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import pandas as pd
import numpy as np

# --- НАСТРОЙКА БАЗЫ ДАННЫХ (SQLAlchemy) ---
Base = declarative_base()
engine = create_engine('sqlite:///matrix_project.db', echo=False)
Session = sessionmaker(bind=engine)
session = Session()

class User(Base):
    __tablename__ = 'user'
    id = Column(Integer, primary_key=True)
    username = Column(String(80), unique=True, nullable=False)
    matrices = relationship("Matrix", backref="author")

class Matrix(Base):
    __tablename__ = 'matrix'
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    rows = Column(Integer, nullable=False)
    cols = Column(Integer, nullable=False)
    user_id = Column(Integer, ForeignKey('user.id'), nullable=False)
    elements = relationship("Element", backref="matrix", cascade="all, delete-orphan")

class Element(Base):
    __tablename__ = 'element'
    id = Column(Integer, primary_key=True)
    matrix_id = Column(Integer, ForeignKey('matrix.id'), nullable=False)
    row_idx = Column(Integer, nullable=False)
    col_idx = Column(Integer, nullable=False)
    value = Column(Float, nullable=False)

# Создаем таблицы
Base.metadata.create_all(engine)

# --- ФУНКЦИИ ---
matrix_inputs = []
matrix_container = None

def generate_matrix_inputs():
    global matrix_inputs
    matrix_container.clear()
    matrix_inputs.clear()
    
    try:
        rows = int(rows_input.value)
        cols = int(cols_input.value)
    except ValueError:
        ui.notify('Введите корректные числа!', color='negative')
        return

    with matrix_container:
        with ui.grid(columns=cols).classes('gap-2'):
            for i in range(rows):
                row_inputs = []
                for j in range(cols):
                    inp = ui.input(value='0').classes('w-16').props('dense')
                    row_inputs.append(inp)
                matrix_inputs.append(row_inputs)

def save_matrix():
    username = name_input.value or 'Гость'
    try:
        matrix_data = []
        for row in matrix_inputs:
            matrix_data.append([float(inp.value) for inp in row])
        
        rows = len(matrix_data)
        cols = len(matrix_data[0])

        user = session.query(User).filter_by(username=username).first()
        if not user:
            user = User(username=username)
            session.add(user)
            session.commit()

        new_matrix = Matrix(name="Матрица из интерфейса", rows=rows, cols=cols, user_id=user.id)
        session.add(new_matrix)
        session.commit()

        for i, row in enumerate(matrix_data):
            for j, val in enumerate(row):
                session.add(Element(matrix_id=new_matrix.id, row_idx=i, col_idx=j, value=val))
        session.commit()

        ui.notify(f'Матрица успешно сохранена в БД! (ID: {new_matrix.id})', color='positive')
    except Exception as e:
        ui.notify(f'Ошибка: {e}', color='negative')

def analyze_data():
    all_elements = session.query(Element).all()
    if not all_elements:
        ui.notify('В базе пока нет матриц для анализа!', color='warning')
        return
    
    data = [{'id': el.id, 'matrix_id': el.matrix_id, 'value': el.value} for el in all_elements]
    df = pd.DataFrame(data)
    
    total_matrices = session.query(Matrix).count()
    total_elements = len(df)
    sum_values = np.sum(df['value'])
    mean_value = np.mean(df['value'])
    max_value = np.max(df['value'])
    
    with ui.dialog() as dialog, ui.card():
        ui.label('Результаты интеллектуального анализа').classes('text-xl font-bold mb-4')
        ui.label(f'Всего матриц в базе: {total_matrices}')
        ui.label(f'Всего элементов (чисел): {total_elements}')
        ui.label(f'Сумма всех элементов: {sum_values}')
        ui.label(f'Среднее значение: {mean_value:.2f}')
        ui.label(f'Максимальный элемент: {max_value}')
        ui.button('Закрыть', on_click=dialog.close)

# --- ПРОГНОЗИРОВАНИЕ (Уровень 3) ---
    # Получаем все матрицы для обучения модели
    all_matrices = session.query(Matrix).order_by(Matrix.id).all()
    if len(all_matrices) >= 2:
        # X - это ID матриц, Y - это их размер (количество элементов)
        X = np.array([[m.id] for m in all_matrices])
        Y = np.array([m.rows * m.cols for m in all_matrices])
        
        # Обучаем простую модель линейной регрессии
        model = LinearRegression()
        model.fit(X, Y)
        
        # Предсказываем размер для следующей матрицы (ID + 1)
        next_id = len(all_matrices) + 1
        predicted_size = model.predict([[next_id]])[0]
        
        ui.label('---').classes('text-gray-400 my-2')
        ui.label(f'Прогноз (ИИ): Размер следующей матрицы будет ~ {int(predicted_size)} элементов').classes('text-green-600 font-bold')
    else:
        ui.label('Для прогноза нужно создать хотя бы 2 матрицы!', classes='text-orange-500 text-sm')
    dialog.open()

def show_all_matrices():
    all_matrices = session.query(Matrix).all()
    if not all_matrices:
        ui.notify('В базе пока нет сохраненных матриц!', color='warning')
        return
    
    rows = []
    for m in all_matrices:
        rows.append({
            'id': m.id,
            'name': m.name,
            'author': m.author.username,
            'size': f'{m.rows}x{m.cols}'
        })
    
    with ui.dialog() as dialog, ui.card().classes('w-full max-w-2xl'):
        ui.label('Список сохраненных матриц').classes('text-xl font-bold mb-4')
        columns = [
            {'name': 'id', 'label': 'ID', 'field': 'id', 'sortable': True},
            {'name': 'name', 'label': 'Название', 'field': 'name', 'sortable': True},
            {'name': 'author', 'label': 'Автор', 'field': 'author'},
            {'name': 'size', 'label': 'Размер', 'field': 'size'},
        ]
        ui.table(columns=columns, rows=rows, row_key='id')
        ui.button('Закрыть', on_click=dialog.close)
    dialog.open()

# --- ОТРИСОВКА СТРАНИЦЫ ---
with ui.column().classes('w-full max-w-2xl mx-auto p-4'):
    ui.label('Обработка матриц').classes('text-2xl font-bold mb-4')
    
    name_input = ui.input('Ваше имя', value='Настя').classes('w-full mb-4')
    
    with ui.row().classes('items-center gap-4 mb-4'):
        rows_input = ui.number('Строки', value=2, min=1, max=10).classes('w-24')
        cols_input = ui.number('Столбцы', value=2, min=1, max=10).classes('w-24')
        ui.button('Сгенерировать поля', on_click=generate_matrix_inputs, color='primary')
    
    matrix_container = ui.column().classes('mb-4')
    
    ui.button('Сохранить матрицу в базу', on_click=save_matrix, color='positive').classes('w-full mt-4')
    
    # Добавляем кнопки для 2 и 3 уровня
    ui.button('Анализ данных (Pandas/NumPy)', on_click=analyze_data, color='purple').classes('w-full mt-2')
    ui.button('Список всех матриц (Таблица)', on_click=show_all_matrices, color='teal').classes('w-full mt-2')

# Запуск приложения
ui.run(title='Матрицы', reload=False, port=8080)
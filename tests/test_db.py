import pytest
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker

# Создаем тестовую базу данных в памяти (она не сохранится на диске)
Base = declarative_base()
engine = create_engine('sqlite:///:memory:')
Session = sessionmaker(bind=engine)

class TestUser(Base):
    __tablename__ = 'test_user'
    id = Column(Integer, primary_key=True)
    username = Column(String(50))

def test_database_creation():
    # Создаем таблицы
    Base.metadata.create_all(engine)
    session = Session()
    
    # Записываем данные
    new_user = TestUser(username="TestUser")
    session.add(new_user)
    session.commit()
    
    # Читаем данные
    user = session.query(TestUser).filter_by(username="TestUser").first()
    
    # Проверяем (assert), что данные совпадают
    assert user is not None
    assert user.username == "TestUser"
    
    session.close()
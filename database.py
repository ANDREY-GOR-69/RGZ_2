from app import app, db
from models import User, Medicine
from faker import Faker
import random

def init_db():
    """Инициализация базы данных с тестовыми данными"""
    with app.app_context():
        db.drop_all()
        db.create_all()
        
        # Создаем фармацевта (администратора)
        pharmacist = User(username='pharmacist')
        pharmacist.set_password('PharmacyAdmin123!')  # Пароль для проверки
        pharmacist.role = 'pharmacist'
        db.session.add(pharmacist)
        # Генерируем лекарства
        fake = Faker('ru_RU')
        medicines_data = []
        
        for _ in range(120):  # 120 позиций как в задании
            medicine = Medicine(
                name=fake.catch_phrase(),
                generic_name=fake.word().capitalize() + " " + fake.word(),
                prescription_required=random.choice([True, False]),
                price=round(random.uniform(50, 5000), 2),
                quantity=random.randint(0, 100)
            )
            medicines_data.append(medicine)
        
        db.session.add_all(medicines_data)
        db.session.commit()
        print("База данных инициализирована!")
        print("Логин фармацевта: pharmacist")
        print("Пароль фармацевта: PharmacyAdmin123!")
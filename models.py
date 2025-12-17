from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')  # 'user' или 'pharmacist'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        # Валидация пароля: только латиница, цифры, знаки препинания
        import re
        if not re.match(r'^[\w\d\s\.\-@!#\$%\^&\*\(\)]+$', password):
            raise ValueError('Пароль содержит недопустимые символы')
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Medicine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)  # Торговое название
    generic_name = db.Column(db.String(200))  # Международное непатентованное название
    prescription_required = db.Column(db.Boolean, default=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Валидация цены и количества
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.price <= 0:
            raise ValueError('Цена должна быть положительной')
        if self.quantity < 0:
            raise ValueError('Количество не может быть отрицательным')
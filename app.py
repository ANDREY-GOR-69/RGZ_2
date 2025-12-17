from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///pharmacy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['ITEMS_PER_PAGE'] = 10

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Модель пользователя (теперь с разными ролями)
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')
    
    def set_password(self, password):
        if not re.match(r'^[\w\d\s\.\-@!#\$%\^&\*\(\)]+$', password):
            raise ValueError('Пароль содержит недопустимые символы')
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        return str(self.id)
    
    @property
    def is_active(self):
        return True
    
    @property
    def is_authenticated(self):
        return True
    
    @property
    def is_anonymous(self):
        return False

# Модель лекарства (без изменений)
class Medicine(db.Model):
    __tablename__ = 'medicines'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    generic_name = db.Column(db.String(200))
    prescription_required = db.Column(db.Boolean, default=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, default=0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if self.price <= 0:
            raise ValueError('Цена должна быть положительной')
        if self.quantity < 0:
            raise ValueError('Количество не может быть отрицательным')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Создание 100+ лекарств (без изменений)
def create_medicines():
    medicines_data = [
        # Анальгетики и противовоспалительные (15)
        Medicine(name='Аспирин', generic_name='Acetylsalicylic acid', prescription_required=False, price=150.50, quantity=100),
        Medicine(name='Нурофен', generic_name='Ibuprofen', prescription_required=False, price=320.00, quantity=80),
        Medicine(name='Ибупрофен', generic_name='Ibuprofen', prescription_required=False, price=95.00, quantity=150),
        Medicine(name='Парацетамол', generic_name='Paracetamol', prescription_required=False, price=45.00, quantity=200),
        Medicine(name='Кетонал', generic_name='Ketoprofen', prescription_required=True, price=480.00, quantity=40),
        Medicine(name='Диклофенак', generic_name='Diclofenac', prescription_required=True, price=120.00, quantity=90),
        Medicine(name='Найз', generic_name='Nimesulide', prescription_required=True, price=220.00, quantity=60),
        Medicine(name='Кетанов', generic_name='Ketorolac', prescription_required=True, price=350.00, quantity=30),
        Medicine(name='Мовалис', generic_name='Meloxicam', prescription_required=True, price=650.00, quantity=25),
        Medicine(name='Аркоксиа', generic_name='Etoricoxib', prescription_required=True, price=890.00, quantity=20),
        Medicine(name='Аэртал', generic_name='Aceclofenac', prescription_required=True, price=420.00, quantity=35),
        Medicine(name='Целебрекс', generic_name='Celecoxib', prescription_required=True, price=780.00, quantity=18),
        Medicine(name='Нимесил', generic_name='Nimesulide', prescription_required=True, price=310.00, quantity=45),
        Medicine(name='Брал', generic_name='Metamizole sodium', prescription_required=False, price=180.00, quantity=70),
        Medicine(name='Темпалгин', generic_name='Metamizole sodium', prescription_required=False, price=210.00, quantity=85),
        
        # Антибиотики (15)
        Medicine(name='Амоксиклав', generic_name='Amoxicillin', prescription_required=True, price=850.00, quantity=50),
        Medicine(name='Амоксициллин', generic_name='Amoxicillin', prescription_required=True, price=120.00, quantity=110),
        Medicine(name='Флемоксин Солютаб', generic_name='Amoxicillin', prescription_required=True, price=340.00, quantity=65),
        Medicine(name='Супракс', generic_name='Cefixime', prescription_required=True, price=920.00, quantity=30),
        Medicine(name='Азитромицин', generic_name='Azithromycin', prescription_required=True, price=280.00, quantity=75),
        Medicine(name='Сумамед', generic_name='Azithromycin', prescription_required=True, price=490.00, quantity=40),
        Medicine(name='Цефтриаксон', generic_name='Ceftriaxone', prescription_required=True, price=150.00, quantity=25),
        Medicine(name='Ципрофлоксацин', generic_name='Ciprofloxacin', prescription_required=True, price=95.00, quantity=90),
        Medicine(name='Цифран', generic_name='Ciprofloxacin', prescription_required=True, price=320.00, quantity=55),
        Medicine(name='Вильпрафен', generic_name='Josamycin', prescription_required=True, price=670.00, quantity=20),
        Medicine(name='Кларитромицин', generic_name='Clarithromycin', prescription_required=True, price=410.00, quantity=35),
        Medicine(name='Доксициклин', generic_name='Doxycycline', prescription_required=True, price=180.00, quantity=60),
        Medicine(name='Тетрациклин', generic_name='Tetracycline', prescription_required=True, price=85.00, quantity=95),
        Medicine(name='Левомицетин', generic_name='Chloramphenicol', prescription_required=True, price=65.00, quantity=120),
        Medicine(name='Бисептол', generic_name='Co-trimoxazole', prescription_required=True, price=140.00, quantity=80),
        
        # Желудочно-кишечные (15)
        Medicine(name='Мезим', generic_name='Pancreatin', prescription_required=False, price=240.00, quantity=110),
        Medicine(name='Фестал', generic_name='Pancreatin', prescription_required=False, price=290.00, quantity=95),
        Medicine(name='Креон', generic_name='Pancreatin', prescription_required=True, price=680.00, quantity=40),
        Medicine(name='Омез', generic_name='Omeprazole', prescription_required=False, price=320.00, quantity=85),
        Medicine(name='Омепразол', generic_name='Omeprazole', prescription_required=False, price=95.00, quantity=150),
        Medicine(name='Нольпаза', generic_name='Pantoprazole', prescription_required=True, price=420.00, quantity=50),
        Medicine(name='Де-Нол', generic_name='Bismuth tripotassium dicitrate', prescription_required=True, price=890.00, quantity=30),
        Medicine(name='Маалокс', generic_name='Aluminium hydroxide', prescription_required=False, price=180.00, quantity=120),
        Medicine(name='Гастал', generic_name='Algeldrate', prescription_required=False, price=210.00, quantity=95),
        Medicine(name='Ренни', generic_name='Calcium carbonate', prescription_required=False, price=160.00, quantity=140),
        Medicine(name='Смекта', generic_name='Diosmectite', prescription_required=False, price=180.00, quantity=150),
        Medicine(name='Энтеросгель', generic_name='Polymethylsiloxane polyhydrate', prescription_required=False, price=420.00, quantity=70),
        Medicine(name='Полисорб', generic_name='Silicon dioxide', prescription_required=False, price=310.00, quantity=90),
        Medicine(name='Активированный уголь', generic_name='Activated charcoal', prescription_required=False, price=25.00, quantity=300),
        Medicine(name='Лоперамид', generic_name='Loperamide', prescription_required=False, price=120.00, quantity=60),
        
        # Сердечно-сосудистые (15)
        Medicine(name='Эналаприл', generic_name='Enalapril', prescription_required=True, price=85.00, quantity=130),
        Medicine(name='Лизиноприл', generic_name='Lisinopril', prescription_required=True, price=120.00, quantity=110),
        Medicine(name='Амлодипин', generic_name='Amlodipine', prescription_required=True, price=95.00, quantity=125),
        Medicine(name='Бисопролол', generic_name='Bisoprolol', prescription_required=True, price=140.00, quantity=90),
        Medicine(name='Метопролол', generic_name='Metoprolol', prescription_required=True, price=110.00, quantity=105),
        Medicine(name='Верапамил', generic_name='Verapamil', prescription_required=True, price=160.00, quantity=75),
        Medicine(name='Нитроглицерин', generic_name='Nitroglycerin', prescription_required=True, price=65.00, quantity=180),
        Medicine(name='Валокордин', generic_name='Phenobarbital', prescription_required=True, price=160.00, quantity=40),
        Medicine(name='Корвалол', generic_name='Phenobarbital', prescription_required=True, price=140.00, quantity=55),
        Medicine(name='Валидол', generic_name='Menthol', prescription_required=False, price=45.00, quantity=200),
        Medicine(name='Аспаркам', generic_name='Potassium aspartate', prescription_required=False, price=75.00, quantity=160),
        Medicine(name='Панангин', generic_name='Potassium aspartate', prescription_required=False, price=180.00, quantity=95),
        Medicine(name='Кардиомагнил', generic_name='Acetylsalicylic acid', prescription_required=False, price=320.00, quantity=80),
        Medicine(name='Тромбо АСС', generic_name='Acetylsalicylic acid', prescription_required=False, price=210.00, quantity=100),
        Medicine(name='Аторис', generic_name='Atorvastatin', prescription_required=True, price=580.00, quantity=35),
        
        # Противовирусные (15)
        Medicine(name='Арбидол', generic_name='Umifenovir', prescription_required=False, price=450.00, quantity=60),
        Medicine(name='Кагоцел', generic_name='Kagocel', prescription_required=False, price=380.00, quantity=70),
        Medicine(name='Ингавирин', generic_name='Imidazolyl ethanamide pentanedioic acid', prescription_required=True, price=520.00, quantity=45),
        Medicine(name='Оциллококцинум', generic_name='Anas barbariae hepatis et cordis extractum', prescription_required=False, price=410.00, quantity=55),
        Medicine(name='Анаферон', generic_name='Antibodies to interferon gamma', prescription_required=False, price=290.00, quantity=85),
        Medicine(name='Эргоферон', generic_name='Antibodies to interferon gamma', prescription_required=False, price=380.00, quantity=65),
        Medicine(name='Циклоферон', generic_name='Acridoneacetic acid', prescription_required=True, price=340.00, quantity=50),
        Medicine(name='Амиксин', generic_name='Tilorone', prescription_required=True, price=620.00, quantity=30),
        Medicine(name='Лавомакс', generic_name='Tilorone', prescription_required=True, price=580.00, quantity=35),
        Medicine(name='Виферон', generic_name='Interferon alfa-2b', prescription_required=False, price=320.00, quantity=75),
        Medicine(name='Гриппферон', generic_name='Interferon alfa-2b', prescription_required=False, price=280.00, quantity=80),
        Medicine(name='Тамифлю', generic_name='Oseltamivir', prescription_required=True, price=1250.00, quantity=15),
        Medicine(name='Реленза', generic_name='Zanamivir', prescription_required=True, price=980.00, quantity=18),
        Medicine(name='Ацикловир', generic_name='Acyclovir', prescription_required=True, price=180.00, quantity=90),
        Medicine(name='Валтрекс', generic_name='Valacyclovir', prescription_required=True, price=1250.00, quantity=20),
        
        # Антигистаминные (10)
        Medicine(name='Супрастин', generic_name='Chloropyramine', prescription_required=False, price=150.00, quantity=95),
        Medicine(name='Кларитин', generic_name='Loratadine', prescription_required=False, price=280.00, quantity=90),
        Medicine(name='Зодак', generic_name='Cetirizine', prescription_required=False, price=310.00, quantity=70),
        Medicine(name='Цетрин', generic_name='Cetirizine', prescription_required=False, price=240.00, quantity=85),
        Medicine(name='Эриус', generic_name='Desloratadine', prescription_required=True, price=520.00, quantity=40),
        Medicine(name='Телфаст', generic_name='Fexofenadine', prescription_required=True, price=450.00, quantity=45),
        Medicine(name='Фенистил', generic_name='Dimetindene', prescription_required=False, price=380.00, quantity=60),
        Medicine(name='Кестин', generic_name='Ebastine', prescription_required=True, price=410.00, quantity=35),
        Medicine(name='Лоратадин', generic_name='Loratadine', prescription_required=False, price=85.00, quantity=150),
        Medicine(name='Диазолин', generic_name='Mebhydrolin', prescription_required=False, price=65.00, quantity=180),
        
        # Неврологические (10)
        Medicine(name='Фенибут', generic_name='Aminophenylbutyric acid', prescription_required=True, price=420.00, quantity=50),
        Medicine(name='Афобазол', generic_name='Fabomotizole', prescription_required=False, price=480.00, quantity=45),
        Medicine(name='Тенотен', generic_name='Antibodies to brain-specific protein S-100', prescription_required=False, price=320.00, quantity=70),
        Medicine(name='Глицин', generic_name='Glycine', prescription_required=False, price=45.00, quantity=250),
        Medicine(name='Ново-Пассит', generic_name='Herbal extract', prescription_required=False, price=290.00, quantity=65),
        Medicine(name='Персен', generic_name='Herbal extract', prescription_required=False, price=340.00, quantity=55),
        Medicine(name='Адаптол', generic_name='Mebicar', prescription_required=True, price=580.00, quantity=30),
        Medicine(name='Феназепам', generic_name='Bromdihydrochlorphenylbenzodiazepine', prescription_required=True, price=320.00, quantity=25),
        Medicine(name='Грандаксин', generic_name='Tofisopam', prescription_required=True, price=650.00, quantity=20),
        Medicine(name='Мильгамма', generic_name='B vitamins', prescription_required=True, price=720.00, quantity=35),
        
        # Местные средства (5)
        Medicine(name='Бепантен', generic_name='Dexpanthenol', prescription_required=False, price=320.00, quantity=80),
        Medicine(name='Левомеколь', generic_name='Chloramphenicol', prescription_required=False, price=95.00, quantity=150),
        Medicine(name='Троксевазин', generic_name='Troxerutin', prescription_required=False, price=240.00, quantity=90),
        Medicine(name='Фастум гель', generic_name='Ketoprofen', prescription_required=False, price=320.00, quantity=75),
        Medicine(name='Вольтарен Эмульгель', generic_name='Diclofenac', prescription_required=False, price=450.00, quantity=55),
    ]
    return medicines_data

# Инициализация БД с пользователями
def init_database():
    with app.app_context():
        # Удаляем старые таблицы
        db.drop_all()
        # Создаем новые
        db.create_all()
        
        # Создаем фармацевта (админа)
        pharmacist = User(username='pharmacist', role='pharmacist')
        pharmacist.set_password('PharmacyAdmin123!')
        
        # Создаем тестового обычного пользователя
        test_user = User(username='user123', role='user')
        test_user.set_password('UserPass123!')
        
        db.session.add(pharmacist)
        db.session.add(test_user)
        
        # Создаем лекарства
        medicines = create_medicines()
        db.session.add_all(medicines)
        
        db.session.commit()
        print(f"✅ База данных создана!")
        print(f"✅ Добавлено {len(medicines)} лекарств")
        print(f"✅ Фармацевт: pharmacist / PharmacyAdmin123!")
        print(f"✅ Обычный пользователь: user123 / UserPass123!")

# Контекстный процессор
@app.context_processor
def inject_student_info():
    return dict(
        student_name="Горшков Андрей Масимович",
        student_group="ФБИ-33"
    )

# ========== РОУТЫ ДЛЯ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ ==========

# Главная страница
@app.route('/')
def index():
    total = Medicine.query.count()
    available = Medicine.query.filter(Medicine.quantity > 0).count()
    return render_template('index.html', 
                         total_medicines=total, 
                         available_medicines=available)

# Поиск лекарств
@app.route('/search', methods=['GET'])
def search():
    from sqlalchemy import or_
    
    page = request.args.get('page', 1, type=int)
    name = request.args.get('name', '').strip()
    min_price = request.args.get('min_price', type=float)
    max_price = request.args.get('max_price', type=float)
    prescription = request.args.get('prescription', type=str)
    
    query = Medicine.query
    
    if name:
        query = query.filter(or_(
            Medicine.name.ilike(f'%{name}%'),
            Medicine.generic_name.ilike(f'%{name}%')
        ))
    
    if min_price is not None:
        query = query.filter(Medicine.price >= min_price)
    
    if max_price is not None:
        query = query.filter(Medicine.price <= max_price)
    
    if prescription == 'yes':
        query = query.filter(Medicine.prescription_required == True)
    elif prescription == 'no':
        query = query.filter(Medicine.prescription_required == False)
    
    medicines = query.paginate(page=page, per_page=app.config['ITEMS_PER_PAGE'], error_out=False)
    
    search_params = {}
    if name:
        search_params['name'] = name
    if min_price is not None:
        search_params['min_price'] = min_price
    if max_price is not None:
        search_params['max_price'] = max_price
    if prescription:
        search_params['prescription'] = prescription
    
    return render_template('search_results.html', 
                         medicines=medicines,
                         search_params=search_params,
                         current_page=page)

# ========== АУТЕНТИФИКАЦИЯ ==========

# Регистрация нового пользователя
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Валидация
        errors = []
        
        # Проверка логина
        if not re.match(r'^[\w\d\.\-_]+$', username):
            errors.append('Логин содержит недопустимые символы')
        
        # Проверка длины логина
        if len(username) < 3 or len(username) > 80:
            errors.append('Логин должен быть от 3 до 80 символов')
        
        # Проверка пароля
        if len(password) < 6:
            errors.append('Пароль должен быть не менее 6 символов')
        
        # Проверка совпадения паролей
        if password != confirm_password:
            errors.append('Пароли не совпадают')
        
        # Проверка существования пользователя
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            errors.append('Пользователь с таким логином уже существует')
        
        # Если есть ошибки - показываем их
        if errors:
            for error in errors:
                flash(error, 'error')
        else:
            try:
                # Создание нового пользователя
                new_user = User(username=username, role='user')  # Все новые пользователи - обычные
                new_user.set_password(password)
                
                db.session.add(new_user)
                db.session.commit()
                
                flash('Регистрация успешна! Теперь вы можете войти.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                flash(f'Ошибка при регистрации: {str(e)}', 'error')
    
    return render_template('register.html')

# Вход в систему
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # Редирект в зависимости от роли
        if current_user.role == 'pharmacist':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Вы успешно вошли в систему', 'success')
            
            # Редирект в зависимости от роли
            if user.role == 'pharmacist':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('index'))
        else:
            flash('Неверный логин или пароль', 'error')
    
    return render_template('login.html')

# Выход из системы
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы', 'info')
    return redirect(url_for('index'))

# ========== ЛИЧНЫЙ КАБИНЕТ ПОЛЬЗОВАТЕЛЯ ==========

# Профиль пользователя
@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html', user=current_user)

# Удаление аккаунта пользователя
@app.route('/delete_account', methods=['POST'])
@login_required
def delete_account():
    if current_user.role == 'pharmacist':
        flash('Фармацевт не может удалить свой аккаунт', 'error')
        return redirect(url_for('profile'))
    
    try:
        # Удаляем пользователя из БД
        db.session.delete(current_user)
        db.session.commit()
        logout_user()
        flash('Ваш аккаунт успешно удален', 'info')
    except Exception as e:
        flash(f'Ошибка при удалении аккаунта: {str(e)}', 'error')
    
    return redirect(url_for('index'))

# ========== ПАНЕЛЬ ФАРМАЦЕВТА ==========

# Панель фармацевта
@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role != 'pharmacist':
        flash('Доступ запрещен. Только фармацевты имеют доступ к этой странице.', 'error')
        return redirect(url_for('index'))
    
    medicines = Medicine.query.order_by(Medicine.name).all()
    return render_template('admin_dashboard.html', medicines=medicines)

# Добавление лекарства
@app.route('/admin/medicine', methods=['POST'])
@login_required
def add_medicine():
    if current_user.role != 'pharmacist':
        flash('Доступ запрещен', 'error')
        return redirect(url_for('index'))
    
    try:
        medicine = Medicine(
            name=request.form['name'],
            generic_name=request.form.get('generic_name', ''),
            prescription_required='prescription_required' in request.form,
            price=float(request.form['price']),
            quantity=int(request.form['quantity'])
        )
        db.session.add(medicine)
        db.session.commit()
        flash('Лекарство добавлено', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
    
    return redirect(url_for('admin_dashboard'))

# Обновление лекарства
@app.route('/admin/medicine/<int:id>', methods=['POST'])
@login_required
def update_medicine(id):
    if current_user.role != 'pharmacist':
        flash('Доступ запрещен', 'error')
        return redirect(url_for('index'))
    
    medicine = Medicine.query.get_or_404(id)
    try:
        medicine.name = request.form['name']
        medicine.generic_name = request.form.get('generic_name', '')
        medicine.prescription_required = 'prescription_required' in request.form
        medicine.price = float(request.form['price'])
        medicine.quantity = int(request.form['quantity'])
        db.session.commit()
        flash('Лекарство обновлено', 'success')
    except Exception as e:
        flash(f'Ошибка: {str(e)}', 'error')
    
    return redirect(url_for('admin_dashboard'))

# Удаление лекарства
@app.route('/admin/medicine/<int:id>/delete', methods=['POST'])
@login_required
def delete_medicine(id):
    if current_user.role != 'pharmacist':
        flash('Доступ запрещен', 'error')
        return redirect(url_for('index'))
    
    medicine = Medicine.query.get_or_404(id)
    db.session.delete(medicine)
    db.session.commit()
    flash('Лекарство удалено', 'success')
    return redirect(url_for('admin_dashboard'))

# Инициализация БД
init_database()

if __name__ == '__main__':
    app.run(debug=True)
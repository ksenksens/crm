import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import hashlib
from datetime import datetime
import csv
import os
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np


# ==================== КЛАСС ДЛЯ СТИЛЕЙ ====================
class AppStyle:
    # Цветовая схема
    BG_COLOR = "#f0f2f5"  # Светло-серый фон
    HEADER_COLOR = "#2c3e50"  # Темно-синий для заголовков
    BUTTON_COLOR = "#3498db"  # Синий для кнопок
    BUTTON_HOVER = "#2980b9"  # Темно-синий при наведении
    SUCCESS_COLOR = "#2ecc71"  # Зеленый для успеха
    WARNING_COLOR = "#e74c3c"  # Красный для предупреждений
    CARD_COLOR = "#ffffff"  # Белый для карточек
    TEXT_COLOR = "#2c3e50"  # Темный текст
    BORDER_COLOR = "#bdc3c7"  # Серый для границ

    # Шрифты
    TITLE_FONT = ("Segoe UI", 18, "bold")
    HEADER_FONT = ("Segoe UI", 14, "bold")
    NORMAL_FONT = ("Segoe UI", 11)
    SMALL_FONT = ("Segoe UI", 9)

    @staticmethod
    def apply_style():
        style = ttk.Style()
        style.theme_use('clam')

        # Настройка цветов для ttk виджетов
        style.configure('TLabel', font=AppStyle.NORMAL_FONT, background=AppStyle.BG_COLOR,
                        foreground=AppStyle.TEXT_COLOR)
        style.configure('TButton', font=AppStyle.NORMAL_FONT, background=AppStyle.BUTTON_COLOR, foreground='white')
        style.map('TButton',
                  background=[('active', AppStyle.BUTTON_HOVER), ('pressed', AppStyle.BUTTON_HOVER)],
                  foreground=[('active', 'white')])

        style.configure('Header.TLabel', font=AppStyle.HEADER_FONT, background=AppStyle.BG_COLOR,
                        foreground=AppStyle.HEADER_COLOR)
        style.configure('Title.TLabel', font=AppStyle.TITLE_FONT, background=AppStyle.BG_COLOR,
                        foreground=AppStyle.HEADER_COLOR)

        style.configure('TFrame', background=AppStyle.BG_COLOR)
        style.configure('Card.TFrame', background=AppStyle.CARD_COLOR, relief='solid', borderwidth=1)

        style.configure('Treeview', font=AppStyle.NORMAL_FONT, background='white', foreground=AppStyle.TEXT_COLOR,
                        fieldbackground='white')
        style.configure('Treeview.Heading', font=('Segoe UI', 11, 'bold'), background=AppStyle.HEADER_COLOR,
                        foreground='white')
        style.map('Treeview.Heading', background=[('active', AppStyle.BUTTON_COLOR)])

        style.configure('TNotebook', background=AppStyle.BG_COLOR)
        style.configure('TNotebook.Tab', font=AppStyle.NORMAL_FONT, padding=[10, 5])
        style.map('TNotebook.Tab', background=[('selected', AppStyle.CARD_COLOR)])

        style.configure('TEntry', fieldbackground='white', foreground=AppStyle.TEXT_COLOR)
        style.configure('TCombobox', fieldbackground='white', foreground=AppStyle.TEXT_COLOR)


# ==================== КЛАСС БАЗЫ ДАННЫХ ====================
class Database:
    def __init__(self, db_name='crm_system.db'):
        self.db_name = db_name
        # Удаляем старую базу данных для пересоздания
        if os.path.exists(db_name):
            os.remove(db_name)

        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
        self.insert_sample_data()

    def create_tables(self):
        # Таблица пользователей
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS Users
                            (
                                id_user
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                full_name
                                TEXT
                                NOT
                                NULL,
                                login
                                TEXT
                                NOT
                                NULL
                                UNIQUE,
                                password
                                TEXT
                                NOT
                                NULL,
                                role
                                TEXT
                                NOT
                                NULL
                                CHECK (
                                role
                                IN
                            (
                                'Администратор',
                                'Менеджер',
                                'Руководитель',
                                'Поддержка'
                            ))
                                )
                            ''')

        # Таблица клиентов
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS Client
                            (
                                id_client
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                name
                                TEXT
                                NOT
                                NULL,
                                contacts
                                TEXT
                                NOT
                                NULL,
                                status
                                TEXT
                                CHECK (
                                status
                                IN
                            (
                                'Потенциальный',
                                'Текущий',
                                'Архив'
                            ))
                                )
                            ''')

        # Таблица сделок
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS Deal
                            (
                                id_deal
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                id_client
                                INTEGER
                                NOT
                                NULL,
                                id_user
                                INTEGER
                                NOT
                                NULL,
                                amount
                                INTEGER
                                NOT
                                NULL,
                                stage
                                TEXT
                                NOT
                                NULL
                                CHECK (
                                stage
                                IN
                            (
                                'Выставление КП',
                                'Переговоры',
                                'Закрытие'
                            )),
                                status TEXT NOT NULL CHECK
                            (
                                status
                                IN
                            (
                                'Успешно',
                                'Неуспешно',
                                'В работе'
                            )),
                                date DATE NOT NULL,
                                FOREIGN KEY
                            (
                                id_client
                            ) REFERENCES Client
                            (
                                id_client
                            ),
                                FOREIGN KEY
                            (
                                id_user
                            ) REFERENCES Users
                            (
                                id_user
                            )
                                )
                            ''')

        # Таблица обращений
        self.cursor.execute('''
                            CREATE TABLE IF NOT EXISTS Request
                            (
                                id_request
                                INTEGER
                                PRIMARY
                                KEY
                                AUTOINCREMENT,
                                id_client
                                INTEGER
                                NOT
                                NULL,
                                id_user
                                INTEGER
                                NOT
                                NULL,
                                channel
                                TEXT
                                NOT
                                NULL
                                CHECK (
                                channel
                                IN
                            (
                                'Телефон',
                                'e-mail',
                                'сайт'
                            )),
                                status TEXT NOT NULL CHECK
                            (
                                status
                                IN
                            (
                                'Новое',
                                'В работе',
                                'Закрыто'
                            )),
                                description TEXT,
                                date DATE NOT NULL,
                                FOREIGN KEY
                            (
                                id_client
                            ) REFERENCES Client
                            (
                                id_client
                            ),
                                FOREIGN KEY
                            (
                                id_user
                            ) REFERENCES Users
                            (
                                id_user
                            )
                                )
                            ''')

        self.conn.commit()

    def insert_sample_data(self):
        # Проверяем, есть ли уже данные
        self.cursor.execute("SELECT COUNT(*) FROM Users")
        if self.cursor.fetchone()[0] == 0:
            # Добавляем тестовых пользователей
            users = [
                ('Администратор Системы', 'admin', self.hash_password('admin123'), 'Администратор'),
                ('Менеджер Иванов', 'manager', self.hash_password('manager123'), 'Менеджер'),
                ('Руководитель Петров', 'director', self.hash_password('director123'), 'Руководитель'),
                ('Поддержка Сидорова', 'support', self.hash_password('support123'), 'Поддержка'),
                ('Менеджер Сергеев', 'manager2', self.hash_password('manager123'), 'Менеджер')
            ]
            self.cursor.executemany(
                "INSERT INTO Users (full_name, login, password, role) VALUES (?, ?, ?, ?)",
                users
            )

            # Добавляем тестовых клиентов
            clients = [
                ('ООО "Ромашка"', 'тел: +7-999-123-45-67, email: romashka@mail.ru', 'Текущий'),
                ('ИП Сергеев А.В.', 'тел: +7-888-765-43-21', 'Потенциальный'),
                ('ЗАО "Вектор"', 'email: vector@company.com', 'Архив'),
                ('АО "ТехноПром"', 'тел: +7-777-111-22-33', 'Текущий')
            ]
            self.cursor.executemany(
                "INSERT INTO Client (name, contacts, status) VALUES (?, ?, ?)",
                clients
            )

            # Добавляем тестовые сделки
            deals = [
                (1, 2, 150000, 'Переговоры', 'В работе', '2024-01-10'),
                (2, 2, 75000, 'Выставление КП', 'В работе', '2024-01-12'),
                (1, 2, 200000, 'Закрытие', 'Успешно', '2024-01-05'),
                (3, 5, 300000, 'Переговоры', 'В работе', '2024-01-15')
            ]
            self.cursor.executemany(
                "INSERT INTO Deal (id_client, id_user, amount, stage, status, date) VALUES (?, ?, ?, ?, ?, ?)",
                deals
            )

            # Добавляем тестовые обращения
            requests = [
                (1, 4, 'Телефон', 'Закрыто', 'Консультация по продукции', '2024-01-15'),
                (2, 4, 'e-mail', 'В работе', 'Вопрос по доставке', '2024-01-16'),
                (1, 2, 'сайт', 'Новое', 'Запрос КП', '2024-01-17'),
                (4, 4, 'Телефон', 'В работе', 'Техническая поддержка', '2024-01-18')
            ]
            self.cursor.executemany(
                "INSERT INTO Request (id_client, id_user, channel, status, description, date) VALUES (?, ?, ?, ?, ?, ?)",
                requests
            )

            self.conn.commit()

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def authenticate_user(self, login, password):
        hashed_password = self.hash_password(password)
        self.cursor.execute(
            "SELECT id_user, full_name, role FROM Users WHERE login = ? AND password = ?",
            (login, hashed_password)
        )
        return self.cursor.fetchone()

    def execute_query(self, query, params=()):
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except Exception as e:
            messagebox.showerror("Ошибка базы данных", str(e))
            return False

    def fetch_all(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def fetch_one(self, query, params=()):
        self.cursor.execute(query, params)
        return self.cursor.fetchone()


# ==================== ОКНО АВТОРИЗАЦИИ ====================
class AuthWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.create_widgets()

    def create_widgets(self):
        self.root.title("CRM System - Авторизация")
        self.root.geometry("500x400")
        self.root.resizable(False, False)

        # Центрируем окно
        self.center_window()

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(pady=(0, 30))

        ttk.Label(header_frame, text="CRM Система", style='Title.TLabel').pack()
        ttk.Label(header_frame, text="Управление взаимоотношениями с клиентами",
                  font=AppStyle.NORMAL_FONT, foreground=AppStyle.HEADER_COLOR).pack()

        # Карточка с формой
        card_frame = ttk.Frame(main_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.X, pady=20)

        # Внутренний отступ для карточки
        inner_frame = ttk.Frame(card_frame, padding="20")
        inner_frame.pack(fill=tk.X)

        # Поле логина
        login_frame = ttk.Frame(inner_frame)
        login_frame.pack(fill=tk.X, pady=(10, 15))

        ttk.Label(login_frame, text="Логин:", font=AppStyle.NORMAL_FONT).pack(anchor='w')
        self.login_entry = ttk.Entry(login_frame, font=AppStyle.NORMAL_FONT)
        self.login_entry.pack(fill=tk.X, pady=(5, 0))
        self.login_entry.focus()

        # Поле пароля
        password_frame = ttk.Frame(inner_frame)
        password_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(password_frame, text="Пароль:", font=AppStyle.NORMAL_FONT).pack(anchor='w')
        self.password_entry = ttk.Entry(password_frame, font=AppStyle.NORMAL_FONT, show="*")
        self.password_entry.pack(fill=tk.X, pady=(5, 0))

        # Кнопка входа
        btn_frame = ttk.Frame(inner_frame)
        btn_frame.pack(fill=tk.X)

        self.login_btn = tk.Button(btn_frame, text="ВОЙТИ В СИСТЕМУ",
                                   bg=AppStyle.BUTTON_COLOR, fg='white',
                                   font=('Segoe UI', 12, 'bold'),
                                   relief='flat', cursor='hand2',
                                   command=self.authenticate)
        self.login_btn.pack(fill=tk.X, pady=10)

        # Эффект наведения для кнопки
        self.login_btn.bind('<Enter>', lambda e: self.login_btn.config(bg=AppStyle.BUTTON_HOVER))
        self.login_btn.bind('<Leave>', lambda e: self.login_btn.config(bg=AppStyle.BUTTON_COLOR))

        # Подсказка
        info_frame = ttk.Frame(main_frame)
        info_frame.pack(fill=tk.X, pady=10)

        info_text = "Тестовые данные:\nadmin / admin123 (Админ)\nmanager / manager123 (Менеджер)\ndirector / director123 (Руководитель)\nsupport / support123 (Поддержка)"
        ttk.Label(info_frame, text=info_text, font=AppStyle.SMALL_FONT,
                  foreground='gray', justify='center').pack()

        # Бинд Enter для авторизации
        self.login_entry.bind('<Return>', lambda e: self.authenticate())
        self.password_entry.bind('<Return>', lambda e: self.authenticate())

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def authenticate(self):
        login = self.login_entry.get()
        password = self.password_entry.get()

        if not login or not password:
            messagebox.showerror("Ошибка", "Введите логин и пароль")
            return

        user_data = self.app.db.authenticate_user(login, password)
        if user_data:
            user_id, full_name, role = user_data
            self.app.current_user = {'id': user_id, 'full_name': full_name, 'role': role}
            self.app.show_personal_cabinet()
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")


# ==================== ЛИЧНЫЙ КАБИНЕТ ====================
class PersonalCabinet:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.create_widgets()

    def create_widgets(self):
        self.root.title("CRM System - Личный кабинет")
        self.root.geometry("800x600")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель с информацией о пользователе
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        # Заголовок
        ttk.Label(header_frame, text="Личный кабинет", style='Title.TLabel').pack(side=tk.LEFT)

        # Информация о пользователе
        user_info = self.app.current_user
        user_frame = ttk.Frame(header_frame)
        user_frame.pack(side=tk.RIGHT)

        ttk.Label(user_frame, text=f"👤 {user_info['full_name']}",
                  font=('Segoe UI', 12, 'bold'), foreground=AppStyle.HEADER_COLOR).pack()
        ttk.Label(user_frame, text=f"Роль: {user_info['role']}",
                  font=AppStyle.NORMAL_FONT).pack()

        # Карточка приветствия
        welcome_card = ttk.Frame(main_frame, style='Card.TFrame')
        welcome_card.pack(fill=tk.X, pady=(0, 20))

        welcome_inner = ttk.Frame(welcome_card, padding="15")
        welcome_inner.pack(fill=tk.X)

        ttk.Label(welcome_inner, text=f"Добро пожаловать, {user_info['full_name']}!",
                  font=('Segoe UI', 16, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w')
        ttk.Label(welcome_inner, text="Выберите раздел для работы:",
                  font=AppStyle.NORMAL_FONT).pack(anchor='w', pady=(5, 0))

        # Меню навигации в виде сетки
        menu_frame = ttk.Frame(main_frame)
        menu_frame.pack(fill=tk.BOTH, expand=True)

        buttons = self.get_menu_buttons()

        # Создаем сетку 2x3 для кнопок
        for i, (text, command) in enumerate(buttons):
            row = i // 2
            col = i % 2

            # Создаем карточку для каждой кнопки
            card = ttk.Frame(menu_frame, style='Card.TFrame')
            card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')

            inner = ttk.Frame(card, padding="20")
            inner.pack(fill=tk.BOTH, expand=True)

            btn = tk.Button(inner, text=text, font=('Segoe UI', 14, 'bold'),
                            bg=AppStyle.BUTTON_COLOR, fg='white',
                            relief='flat', cursor='hand2', width=15, height=2,
                            command=command)
            btn.pack(expand=True)

            # Эффект наведения
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg=AppStyle.BUTTON_HOVER))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=AppStyle.BUTTON_COLOR))

        # Настраиваем веса для сетки
        for i in range(2):
            menu_frame.grid_columnconfigure(i, weight=1)
        for i in range(len(buttons) // 2 + 1):
            menu_frame.grid_rowconfigure(i, weight=1)

        # Кнопка выхода
        exit_frame = ttk.Frame(main_frame)
        exit_frame.pack(fill=tk.X, pady=(20, 0))

        exit_btn = tk.Button(exit_frame, text="🚪 ВЫЙТИ ИЗ СИСТЕМЫ",
                             bg=AppStyle.WARNING_COLOR, fg='white',
                             font=('Segoe UI', 11, 'bold'),
                             relief='flat', cursor='hand2',
                             command=self.logout)
        exit_btn.pack(side=tk.RIGHT)

        exit_btn.bind('<Enter>', lambda e: exit_btn.config(bg='#c0392b'))
        exit_btn.bind('<Leave>', lambda e: exit_btn.config(bg=AppStyle.WARNING_COLOR))

    def get_menu_buttons(self):
        role = self.app.current_user['role']
        if role == 'Администратор':
            return [
                ("👥 Пользователи", self.show_users),
                ("📋 Клиенты", self.show_clients),
                ("💼 Сделки", self.show_deals),
                ("📞 Обращения", self.show_requests),
                ("📊 Отчёты", self.show_reports),
                ("📈 Диаграммы", self.show_charts)
            ]
        elif role == 'Менеджер':
            return [
                ("📋 Клиенты", self.show_clients),
                ("💼 Сделки", self.show_deals),
                ("📞 Обращения", self.show_requests)
            ]
        elif role == 'Руководитель':
            return [
                ("📊 Отчёты", self.show_reports),
                ("📈 Диаграммы", self.show_charts),
                ("📋 Клиенты", self.show_clients),
                ("💼 Сделки", self.show_deals)
            ]
        elif role == 'Поддержка':
            return [
                ("📞 Обращения", self.show_requests),
                ("📋 Клиенты", self.show_clients)
            ]
        return []

    def show_clients(self):
        self.app.show_table_window('clients')

    def show_deals(self):
        self.app.show_table_window('deals')

    def show_requests(self):
        self.app.show_table_window('requests')

    def show_users(self):
        self.app.show_table_window('users')

    def show_reports(self):
        self.app.show_reports_window()

    def show_charts(self):
        self.app.show_charts_window()

    def logout(self):
        self.app.current_user = None
        self.app.show_auth_window()


# ==================== БАЗОВОЕ ОКНО ТАБЛИЦЫ ====================
class BaseTableWindow:
    def __init__(self, root, app, table_type):
        self.root = root
        self.app = app
        self.table_type = table_type
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        self.root.title(f"CRM System - {self.get_table_title()}")
        self.root.geometry("1200x700")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text=self.get_table_title(), style='Title.TLabel').pack(side=tk.LEFT)

        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        # Кнопка назад
        back_btn = tk.Button(control_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.LEFT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        # Динамические кнопки
        self.add_action_buttons(control_frame)

        # Кнопка обновления
        refresh_btn = tk.Button(control_frame, text="🔄 ОБНОВИТЬ",
                                bg=AppStyle.SUCCESS_COLOR, fg='white',
                                font=AppStyle.NORMAL_FONT, relief='flat',
                                cursor='hand2', command=self.load_data)
        refresh_btn.pack(side=tk.LEFT, padx=(10, 0))
        refresh_btn.bind('<Enter>', lambda e: refresh_btn.config(bg='#27ae60'))
        refresh_btn.bind('<Leave>', lambda e: refresh_btn.config(bg=AppStyle.SUCCESS_COLOR))

        # Карточка с таблицей
        card_frame = ttk.Frame(main_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.BOTH, expand=True)

        inner_frame = ttk.Frame(card_frame, padding="15")
        inner_frame.pack(fill=tk.BOTH, expand=True)

        # Таблица
        columns = self.get_columns()
        self.tree = ttk.Treeview(inner_frame, columns=columns, show='headings', height=20)

        # Настройка колонок
        for col in columns:
            self.tree.heading(col, text=self.get_column_name(col))
            self.tree.column(col, width=self.get_column_width(col))

        # Scrollbar
        scrollbar = ttk.Scrollbar(inner_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Двойной клик для просмотра
        self.tree.bind('<Double-1>', self.view_record)

    def add_action_buttons(self, control_frame):
        role = self.app.current_user['role']
        table_type = self.table_type

        # Кнопка добавления
        if self.can_add():
            add_btn = tk.Button(control_frame, text="➕ ДОБАВИТЬ",
                                bg=AppStyle.SUCCESS_COLOR, fg='white',
                                font=AppStyle.NORMAL_FONT, relief='flat',
                                cursor='hand2', command=self.add_record)
            add_btn.pack(side=tk.LEFT, padx=(10, 0))
            add_btn.bind('<Enter>', lambda e: add_btn.config(bg='#27ae60'))
            add_btn.bind('<Leave>', lambda e: add_btn.config(bg=AppStyle.SUCCESS_COLOR))

        # Кнопка просмотра
        if table_type in ['clients', 'deals', 'requests']:
            view_btn = tk.Button(control_frame, text="👁️ ПРОСМОТР",
                                 bg=AppStyle.BUTTON_COLOR, fg='white',
                                 font=AppStyle.NORMAL_FONT, relief='flat',
                                 cursor='hand2', command=self.view_record)
            view_btn.pack(side=tk.LEFT, padx=(10, 0))
            view_btn.bind('<Enter>', lambda e: view_btn.config(bg=AppStyle.BUTTON_HOVER))
            view_btn.bind('<Leave>', lambda e: view_btn.config(bg=AppStyle.BUTTON_COLOR))

        # Кнопка изменения
        if self.can_edit():
            edit_btn = tk.Button(control_frame, text="✏️ ИЗМЕНИТЬ",
                                 bg=AppStyle.BUTTON_COLOR, fg='white',
                                 font=AppStyle.NORMAL_FONT, relief='flat',
                                 cursor='hand2', command=self.edit_record)
            edit_btn.pack(side=tk.LEFT, padx=(10, 0))
            edit_btn.bind('<Enter>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_HOVER))
            edit_btn.bind('<Leave>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_COLOR))

        # Кнопка удаления
        if self.can_delete():
            delete_btn = tk.Button(control_frame, text="🗑️ УДАЛИТЬ",
                                   bg=AppStyle.WARNING_COLOR, fg='white',
                                   font=AppStyle.NORMAL_FONT, relief='flat',
                                   cursor='hand2', command=self.delete_record)
            delete_btn.pack(side=tk.LEFT, padx=(10, 0))
            delete_btn.bind('<Enter>', lambda e: delete_btn.config(bg='#c0392b'))
            delete_btn.bind('<Leave>', lambda e: delete_btn.config(bg=AppStyle.WARNING_COLOR))

    def can_add(self):
        role = self.app.current_user['role']
        table_type = self.table_type

        if table_type == 'users':
            return role == 'Администратор'
        elif table_type == 'clients':
            return role in ['Администратор', 'Менеджер']
        elif table_type == 'deals':
            return role in ['Администратор', 'Менеджер']
        elif table_type == 'requests':
            return role in ['Администратор', 'Менеджер', 'Поддержка']
        return False

    def can_edit(self):
        role = self.app.current_user['role']
        table_type = self.table_type

        if table_type == 'users':
            return role == 'Администратор'
        elif table_type == 'clients':
            return role in ['Администратор', 'Менеджер']
        elif table_type == 'deals':
            return role in ['Администратор', 'Менеджер']
        elif table_type == 'requests':
            return role in ['Администратор', 'Менеджер', 'Поддержка']
        return False

    def can_delete(self):
        role = self.app.current_user['role']
        table_type = self.table_type

        if table_type == 'users':
            return role == 'Администратор'
        elif table_type == 'clients':
            return role == 'Администратор'
        elif table_type == 'deals':
            return role == 'Администратор'
        elif table_type == 'requests':
            return role == 'Администратор'
        return False

    def get_table_title(self):
        titles = {
            'clients': 'Управление клиентами',
            'deals': 'Управление сделками',
            'requests': 'Управление обращениями',
            'users': 'Управление пользователями'
        }
        return titles.get(self.table_type, 'Таблица')

    def get_columns(self):
        columns = {
            'clients': ['id', 'name', 'contacts', 'status'],
            'deals': ['id', 'client', 'amount', 'stage', 'status', 'manager', 'date'],
            'requests': ['id', 'client', 'channel', 'status', 'date', 'manager'],
            'users': ['id', 'full_name', 'login', 'role']
        }
        return columns.get(self.table_type, [])

    def get_column_name(self, col):
        names = {
            'id': 'ID', 'name': 'Имя/Компания', 'contacts': 'Контакты', 'status': 'Статус',
            'client': 'Клиент', 'manager': 'Ответственный', 'amount': 'Сумма', 'stage': 'Этап',
            'channel': 'Канал', 'date': 'Дата',
            'full_name': 'ФИО', 'login': 'Логин', 'role': 'Роль'
        }
        return names.get(col, col)

    def get_column_width(self, col):
        widths = {
            'id': 60, 'name': 250, 'contacts': 300, 'status': 120,
            'client': 200, 'manager': 200, 'amount': 120, 'stage': 150, 'date': 120,
            'channel': 120, 'full_name': 250, 'login': 150, 'role': 150
        }
        return widths.get(col, 100)

    def load_data(self):
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Загружаем данные
        query = self.get_query()
        data = self.app.db.fetch_all(query)

        for row in data:
            self.tree.insert('', tk.END, values=row)

    def get_query(self):
        queries = {
            'clients': "SELECT id_client, name, contacts, status FROM Client",
            'deals': '''SELECT d.id_deal, c.name, d.amount, d.stage, d.status, u.full_name, d.date
                        FROM Deal d
                                 JOIN Client c ON d.id_client = c.id_client
                                 JOIN Users u ON d.id_user = u.id_user''',
            'requests': '''SELECT r.id_request, c.name, r.channel, r.status, r.date, u.full_name
                           FROM Request r
                                    JOIN Client c ON r.id_client = c.id_client
                                    JOIN Users u ON r.id_user = u.id_user''',
            'users': "SELECT id_user, full_name, login, role FROM Users"
        }
        return queries.get(self.table_type, "")

    def back(self):
        self.app.show_personal_cabinet()

    def add_record(self):
        self.app.show_add_record_window(self.table_type)

    def view_record(self, event=None):
        selection = self.get_selection()
        if selection:
            record_id = selection['values'][0]
            if self.table_type == 'clients':
                self.app.show_client_card(record_id)
            elif self.table_type == 'deals':
                self.app.show_deal_card(record_id)
            elif self.table_type == 'requests':
                self.app.show_request_card(record_id)

    def edit_record(self):
        selection = self.get_selection()
        if selection:
            record_id = selection['values'][0]
            self.app.show_edit_record_window(self.table_type, record_id)

    def delete_record(self):
        selection = self.get_selection()
        if selection:
            record_id = selection['values'][0]
            record_name = selection['values'][1] if len(selection['values']) > 1 else f"ID {record_id}"

            if messagebox.askyesno("Подтверждение удаления",
                                   f"Вы уверены, что хотите удалить '{record_name}'?"):
                if self.delete_from_db(record_id):
                    messagebox.showinfo("Успех", "Запись удалена")
                    self.load_data()

    def get_selection(self):
        selection = self.tree.selection()
        if selection:
            return self.tree.item(selection[0])
        else:
            messagebox.showwarning("Предупреждение", "Выберите запись")
            return None

    def delete_from_db(self, record_id):
        queries = {
            'clients': "DELETE FROM Client WHERE id_client = ?",
            'deals': "DELETE FROM Deal WHERE id_deal = ?",
            'requests': "DELETE FROM Request WHERE id_request = ?",
            'users': "DELETE FROM Users WHERE id_user = ?"
        }
        query = queries.get(self.table_type)
        if query:
            return self.app.db.execute_query(query, (record_id,))
        return False


# ==================== КАРТОЧКА КЛИЕНТА ====================
class ClientCardWindow:
    def __init__(self, root, app, client_id):
        self.root = root
        self.app = app
        self.client_id = client_id
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        self.root.title("Карточка клиента")
        self.root.geometry("1000x700")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Карточка клиента", style='Title.TLabel').pack(side=tk.LEFT)

        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        # Кнопка назад
        back_btn = tk.Button(control_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.LEFT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        role = self.app.current_user['role']
        if role in ['Администратор', 'Менеджер']:
            edit_btn = tk.Button(control_frame, text="✏️ ИЗМЕНИТЬ",
                                 bg=AppStyle.BUTTON_COLOR, fg='white',
                                 font=AppStyle.NORMAL_FONT, relief='flat',
                                 cursor='hand2', command=self.edit_client)
            edit_btn.pack(side=tk.LEFT, padx=(10, 0))
            edit_btn.bind('<Enter>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_HOVER))
            edit_btn.bind('<Leave>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_COLOR))

        if role == 'Администратор':
            delete_btn = tk.Button(control_frame, text="🗑️ УДАЛИТЬ",
                                   bg=AppStyle.WARNING_COLOR, fg='white',
                                   font=AppStyle.NORMAL_FONT, relief='flat',
                                   cursor='hand2', command=self.delete_client)
            delete_btn.pack(side=tk.LEFT, padx=(10, 0))
            delete_btn.bind('<Enter>', lambda e: delete_btn.config(bg='#c0392b'))
            delete_btn.bind('<Leave>', lambda e: delete_btn.config(bg=AppStyle.WARNING_COLOR))

        # Карточка с информацией о клиенте
        info_card = ttk.Frame(main_frame, style='Card.TFrame')
        info_card.pack(fill=tk.X, pady=(0, 20))

        info_inner = ttk.Frame(info_card, padding="15")
        info_inner.pack(fill=tk.X)

        ttk.Label(info_inner, text="Информация о клиенте",
                  font=('Segoe UI', 14, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w', pady=(0, 10))

        self.info_text = tk.Text(info_inner, height=6, font=AppStyle.NORMAL_FONT,
                                 bg='#f8f9fa', relief='flat', padx=10, pady=10)
        self.info_text.pack(fill=tk.X)

        # Карточка с историей сделок
        deals_card = ttk.Frame(main_frame, style='Card.TFrame')
        deals_card.pack(fill=tk.BOTH, expand=True, pady=(0, 20))

        deals_inner = ttk.Frame(deals_card, padding="15")
        deals_inner.pack(fill=tk.BOTH, expand=True)

        ttk.Label(deals_inner, text="История сделок",
                  font=('Segoe UI', 14, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w', pady=(0, 10))

        columns = ['id', 'amount', 'stage', 'status', 'manager', 'date']
        self.deals_tree = ttk.Treeview(deals_inner, columns=columns, show='headings', height=6)

        for col in columns:
            self.deals_tree.heading(col, text=self.get_column_name(col))
            self.deals_tree.column(col, width=150)

        scrollbar_deals = ttk.Scrollbar(deals_inner, orient=tk.VERTICAL, command=self.deals_tree.yview)
        self.deals_tree.configure(yscroll=scrollbar_deals.set)

        self.deals_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_deals.pack(side=tk.RIGHT, fill=tk.Y)

        self.deals_tree.bind('<Double-1>', self.open_deal)

        # Карточка с историей обращений
        requests_card = ttk.Frame(main_frame, style='Card.TFrame')
        requests_card.pack(fill=tk.BOTH, expand=True)

        requests_inner = ttk.Frame(requests_card, padding="15")
        requests_inner.pack(fill=tk.BOTH, expand=True)

        ttk.Label(requests_inner, text="История обращений",
                  font=('Segoe UI', 14, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w', pady=(0, 10))

        columns = ['id', 'channel', 'status', 'date', 'manager']
        self.requests_tree = ttk.Treeview(requests_inner, columns=columns, show='headings', height=6)

        for col in columns:
            self.requests_tree.heading(col, text=self.get_column_name(col))
            self.requests_tree.column(col, width=150)

        scrollbar_requests = ttk.Scrollbar(requests_inner, orient=tk.VERTICAL, command=self.requests_tree.yview)
        self.requests_tree.configure(yscroll=scrollbar_requests.set)

        self.requests_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_requests.pack(side=tk.RIGHT, fill=tk.Y)

        self.requests_tree.bind('<Double-1>', self.open_request)

    def get_column_name(self, col):
        names = {
            'id': 'ID', 'amount': 'Сумма', 'stage': 'Этап', 'status': 'Статус',
            'manager': 'Ответственный', 'date': 'Дата', 'channel': 'Канал'
        }
        return names.get(col, col)

    def load_data(self):
        # Загрузка информации о клиенте
        client_data = self.app.db.fetch_one(
            "SELECT name, contacts, status FROM Client WHERE id_client = ?",
            (self.client_id,)
        )
        if client_data:
            name, contacts, status = client_data
            info = f"Клиент: {name}\nКонтакты: {contacts}\nСтатус: {status}"
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', info)

        # Загрузка сделок клиента
        for item in self.deals_tree.get_children():
            self.deals_tree.delete(item)

        deals = self.app.db.fetch_all(
            '''SELECT d.id_deal, d.amount, d.stage, d.status, u.full_name, d.date
               FROM Deal d
                        JOIN Users u ON d.id_user = u.id_user
               WHERE d.id_client = ?''',
            (self.client_id,)
        )

        for deal in deals:
            self.deals_tree.insert('', tk.END, values=deal)

        # Загрузка обращений клиента
        for item in self.requests_tree.get_children():
            self.requests_tree.delete(item)

        requests = self.app.db.fetch_all(
            '''SELECT r.id_request, r.channel, r.status, r.date, u.full_name
               FROM Request r
                        JOIN Users u ON r.id_user = u.id_user
               WHERE r.id_client = ?''',
            (self.client_id,)
        )

        for request in requests:
            self.requests_tree.insert('', tk.END, values=request)

    def open_deal(self, event):
        selection = self.deals_tree.selection()
        if selection:
            item = self.deals_tree.item(selection[0])
            deal_id = item['values'][0]
            self.app.show_deal_card(deal_id)

    def open_request(self, event):
        selection = self.requests_tree.selection()
        if selection:
            item = self.requests_tree.item(selection[0])
            request_id = item['values'][0]
            self.app.show_request_card(request_id)

    def edit_client(self):
        self.app.show_edit_record_window('clients', self.client_id)
        self.root.destroy()

    def delete_client(self):
        if messagebox.askyesno("Подтверждение",
                               "Удалить клиента? Все связанные сделки и обращения также будут удалены."):
            if self.app.db.execute_query("DELETE FROM Client WHERE id_client = ?", (self.client_id,)):
                messagebox.showinfo("Успех", "Клиент удален")
                self.back()

    def back(self):
        self.root.destroy()


# ==================== КАРТОЧКА СДЕЛКИ ====================
class DealCardWindow:
    def __init__(self, root, app, deal_id):
        self.root = root
        self.app = app
        self.deal_id = deal_id
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        self.root.title("Карточка сделки")
        self.root.geometry("800x600")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Карточка сделки", style='Title.TLabel').pack(side=tk.LEFT)

        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        back_btn = tk.Button(control_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.LEFT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        role = self.app.current_user['role']
        if role in ['Администратор', 'Менеджер']:
            edit_btn = tk.Button(control_frame, text="✏️ ИЗМЕНИТЬ",
                                 bg=AppStyle.BUTTON_COLOR, fg='white',
                                 font=AppStyle.NORMAL_FONT, relief='flat',
                                 cursor='hand2', command=self.edit_deal)
            edit_btn.pack(side=tk.LEFT, padx=(10, 0))
            edit_btn.bind('<Enter>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_HOVER))
            edit_btn.bind('<Leave>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_COLOR))

        if role == 'Администратор':
            delete_btn = tk.Button(control_frame, text="🗑️ УДАЛИТЬ",
                                   bg=AppStyle.WARNING_COLOR, fg='white',
                                   font=AppStyle.NORMAL_FONT, relief='flat',
                                   cursor='hand2', command=self.delete_deal)
            delete_btn.pack(side=tk.LEFT, padx=(10, 0))
            delete_btn.bind('<Enter>', lambda e: delete_btn.config(bg='#c0392b'))
            delete_btn.bind('<Leave>', lambda e: delete_btn.config(bg=AppStyle.WARNING_COLOR))

        # Карточка с информацией
        info_card = ttk.Frame(main_frame, style='Card.TFrame')
        info_card.pack(fill=tk.BOTH, expand=True)

        info_inner = ttk.Frame(info_card, padding="20")
        info_inner.pack(fill=tk.BOTH, expand=True)

        ttk.Label(info_inner, text="Информация о сделке",
                  font=('Segoe UI', 14, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w', pady=(0, 15))

        self.info_text = tk.Text(info_inner, height=8, font=AppStyle.NORMAL_FONT,
                                 bg='#f8f9fa', relief='flat', padx=15, pady=15)
        self.info_text.pack(fill=tk.BOTH, expand=True)

    def load_data(self):
        # Загрузка информации о сделке
        deal_data = self.app.db.fetch_one(
            '''SELECT c.name, d.amount, d.stage, d.status, u.full_name, d.date
               FROM Deal d
                        JOIN Client c ON d.id_client = c.id_client
                        JOIN Users u ON d.id_user = u.id_user
               WHERE d.id_deal = ?''',
            (self.deal_id,)
        )
        if deal_data:
            client, amount, stage, status, manager, date = deal_data
            info = (f"Клиент: {client}\nСумма: {amount} руб.\nЭтап: {stage}\n"
                    f"Статус: {status}\nОтветственный: {manager}\nДата создания: {date}")
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', info)

    def edit_deal(self):
        self.app.show_edit_record_window('deals', self.deal_id)
        self.root.destroy()

    def delete_deal(self):
        if messagebox.askyesno("Подтверждение", "Удалить сделку?"):
            if self.app.db.execute_query("DELETE FROM Deal WHERE id_deal = ?", (self.deal_id,)):
                messagebox.showinfo("Успех", "Сделка удалена")
                self.back()

    def back(self):
        self.root.destroy()


# ==================== КАРТОЧКА ОБРАЩЕНИЯ ====================
class RequestCardWindow:
    def __init__(self, root, app, request_id):
        self.root = root
        self.app = app
        self.request_id = request_id
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        self.root.title("Карточка обращения")
        self.root.geometry("800x600")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Карточка обращения", style='Title.TLabel').pack(side=tk.LEFT)

        # Панель управления
        control_frame = ttk.Frame(main_frame)
        control_frame.pack(fill=tk.X, pady=(0, 15))

        back_btn = tk.Button(control_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.LEFT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        role = self.app.current_user['role']
        if role in ['Администратор', 'Поддержка', 'Менеджер']:
            edit_btn = tk.Button(control_frame, text="✏️ ИЗМЕНИТЬ",
                                 bg=AppStyle.BUTTON_COLOR, fg='white',
                                 font=AppStyle.NORMAL_FONT, relief='flat',
                                 cursor='hand2', command=self.edit_request)
            edit_btn.pack(side=tk.LEFT, padx=(10, 0))
            edit_btn.bind('<Enter>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_HOVER))
            edit_btn.bind('<Leave>', lambda e: edit_btn.config(bg=AppStyle.BUTTON_COLOR))

            close_btn = tk.Button(control_frame, text="✅ ЗАКРЫТЬ",
                                  bg=AppStyle.SUCCESS_COLOR, fg='white',
                                  font=AppStyle.NORMAL_FONT, relief='flat',
                                  cursor='hand2', command=self.close_request)
            close_btn.pack(side=tk.LEFT, padx=(10, 0))
            close_btn.bind('<Enter>', lambda e: close_btn.config(bg='#27ae60'))
            close_btn.bind('<Leave>', lambda e: close_btn.config(bg=AppStyle.SUCCESS_COLOR))

        if role == 'Администратор':
            delete_btn = tk.Button(control_frame, text="🗑️ УДАЛИТЬ",
                                   bg=AppStyle.WARNING_COLOR, fg='white',
                                   font=AppStyle.NORMAL_FONT, relief='flat',
                                   cursor='hand2', command=self.delete_request)
            delete_btn.pack(side=tk.LEFT, padx=(10, 0))
            delete_btn.bind('<Enter>', lambda e: delete_btn.config(bg='#c0392b'))
            delete_btn.bind('<Leave>', lambda e: delete_btn.config(bg=AppStyle.WARNING_COLOR))

        # Карточка с информацией
        info_card = ttk.Frame(main_frame, style='Card.TFrame')
        info_card.pack(fill=tk.BOTH, expand=True)

        info_inner = ttk.Frame(info_card, padding="20")
        info_inner.pack(fill=tk.BOTH, expand=True)

        ttk.Label(info_inner, text="Информация об обращении",
                  font=('Segoe UI', 14, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(anchor='w', pady=(0, 15))

        self.info_text = tk.Text(info_inner, height=10, font=AppStyle.NORMAL_FONT,
                                 bg='#f8f9fa', relief='flat', padx=15, pady=15)
        self.info_text.pack(fill=tk.BOTH, expand=True)

    def load_data(self):
        # Загрузка информации об обращении
        request_data = self.app.db.fetch_one(
            '''SELECT c.name, r.channel, r.status, r.description, u.full_name, r.date
               FROM Request r
                        JOIN Client c ON r.id_client = c.id_client
                        JOIN Users u ON r.id_user = u.id_user
               WHERE r.id_request = ?''',
            (self.request_id,)
        )
        if request_data:
            client, channel, status, description, manager, date = request_data
            info = (f"Клиент: {client}\nКанал: {channel}\nСтатус: {status}\n"
                    f"Описание: {description}\nОтветственный: {manager}\nДата: {date}")
            self.info_text.delete('1.0', tk.END)
            self.info_text.insert('1.0', info)

    def edit_request(self):
        self.app.show_edit_record_window('requests', self.request_id)
        self.root.destroy()

    def close_request(self):
        if messagebox.askyesno("Подтверждение", "Закрыть обращение?"):
            if self.app.db.execute_query(
                    "UPDATE Request SET status = 'Закрыто' WHERE id_request = ?",
                    (self.request_id,)
            ):
                messagebox.showinfo("Успех", "Обращение закрыто")
                self.back()

    def delete_request(self):
        if messagebox.askyesno("Подтверждение", "Удалить обращение?"):
            if self.app.db.execute_query("DELETE FROM Request WHERE id_request = ?", (self.request_id,)):
                messagebox.showinfo("Успех", "Обращение удалено")
                self.back()

    def back(self):
        self.root.destroy()


# ==================== ОКНО ОТЧЁТОВ ====================
class ReportsWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.create_widgets()

    def create_widgets(self):
        self.root.title("CRM System - Отчёты")
        self.root.geometry("800x600")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))

        ttk.Label(header_frame, text="Формирование отчётов", style='Title.TLabel').pack(side=tk.LEFT)

        # Кнопка назад
        back_btn = tk.Button(header_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.RIGHT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        # Карточка с отчётами
        reports_card = ttk.Frame(main_frame, style='Card.TFrame')
        reports_card.pack(fill=tk.BOTH, expand=True)

        reports_inner = ttk.Frame(reports_card, padding="30")
        reports_inner.pack(fill=tk.BOTH, expand=True)

        ttk.Label(reports_inner, text="Доступные отчёты",
                  font=('Segoe UI', 16, 'bold'), foreground=AppStyle.HEADER_COLOR).pack(pady=(0, 30))

        reports = [
            ("📊 Отчёт по сделкам", self.generate_deals_report),
            ("👥 Отчёт по клиентам", self.generate_clients_report),
            ("📞 Отчёт по обращениям", self.generate_requests_report),
            ("📈 Эффективность сотрудников", self.generate_performance_report)
        ]

        for text, command in reports:
            btn = tk.Button(reports_inner, text=text, font=('Segoe UI', 14),
                            bg=AppStyle.BUTTON_COLOR, fg='white',
                            relief='flat', cursor='hand2', width=30, height=2,
                            command=command)
            btn.pack(pady=10)
            btn.bind('<Enter>', lambda e, b=btn: b.config(bg=AppStyle.BUTTON_HOVER))
            btn.bind('<Leave>', lambda e, b=btn: b.config(bg=AppStyle.BUTTON_COLOR))

    def generate_deals_report(self):
        data = self.app.db.fetch_all('''
                                     SELECT c.name      as Клиент,
                                            d.amount    as Сумма,
                                            d.stage     as Этап,
                                            d.status    as Статус,
                                            u.full_name as Менеджер,
                                            d.date      as Дата
                                     FROM Deal d
                                              JOIN Client c ON d.id_client = c.id_client
                                              JOIN Users u ON d.id_user = u.id_user
                                     ORDER BY d.date DESC
                                     ''')
        if data:
            self.save_report("Отчёт по сделкам", ["Клиент", "Сумма", "Этап", "Статус", "Менеджер", "Дата"], data)
        else:
            messagebox.showinfo("Информация", "Нет данных для отчёта")

    def generate_clients_report(self):
        data = self.app.db.fetch_all('''
                                     SELECT name as Клиент, contacts as Контакты, status as Статус
                                     FROM Client
                                     ORDER BY name
                                     ''')
        if data:
            self.save_report("Отчёт по клиентам", ["Клиент", "Контакты", "Статус"], data)
        else:
            messagebox.showinfo("Информация", "Нет данных для отчёта")

    def generate_requests_report(self):
        data = self.app.db.fetch_all('''
                                     SELECT c.name      as Клиент,
                                            r.channel   as Канал,
                                            r.status    as Статус,
                                            r.date      as Дата,
                                            u.full_name as Ответственный
                                     FROM Request r
                                              JOIN Client c ON r.id_client = c.id_client
                                              JOIN Users u ON r.id_user = u.id_user
                                     ORDER BY r.date DESC
                                     ''')
        if data:
            self.save_report("Отчёт по обращениям", ["Клиент", "Канал", "Статус", "Дата", "Ответственный"], data)
        else:
            messagebox.showinfo("Информация", "Нет данных для отчёта")

    def generate_performance_report(self):
        data = self.app.db.fetch_all('''
                                     SELECT u.full_name                                                  as Сотрудник,
                                            u.role                                                       as Роль,
                                            COUNT(DISTINCT d.id_deal)                                    as Количество_сделок,
                                            COUNT(DISTINCT r.id_request)                                 as Количество_обращений,
                                            SUM(CASE WHEN d.status = 'Успешно' THEN d.amount ELSE 0 END) as Сумма_успешных_сделок
                                     FROM Users u
                                              LEFT JOIN Deal d ON u.id_user = d.id_user
                                              LEFT JOIN Request r ON u.id_user = r.id_user
                                     GROUP BY u.id_user, u.full_name, u.role
                                     ''')
        if data:
            self.save_report("Эффективность сотрудников",
                             ["Сотрудник", "Роль", "Количество сделок", "Количество обращений",
                              "Сумма успешных сделок"],
                             data)
        else:
            messagebox.showinfo("Информация", "Нет данных для отчёта")

    def save_report(self, report_name, headers, data):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            title=f"Сохранить {report_name}"
        )
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8-sig') as file:
                    writer = csv.writer(file)
                    writer.writerow(headers)
                    writer.writerows(data)
                messagebox.showinfo("Успех", f"Отчёт сохранён в файл:\n{filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{str(e)}")

    def back(self):
        self.app.show_personal_cabinet()


# ==================== ОКНО ДИАГРАММ ====================
class ChartsWindow:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.create_widgets()

    def create_widgets(self):
        self.root.title("CRM System - Диаграммы и аналитика")
        self.root.geometry("1200x800")

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Верхняя панель
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(header_frame, text="Аналитика и диаграммы", style='Title.TLabel').pack(side=tk.LEFT)

        # Кнопка назад
        back_btn = tk.Button(header_frame, text="← НАЗАД",
                             bg=AppStyle.HEADER_COLOR, fg='white',
                             font=AppStyle.NORMAL_FONT, relief='flat',
                             cursor='hand2', command=self.back)
        back_btn.pack(side=tk.RIGHT)
        back_btn.bind('<Enter>', lambda e: back_btn.config(bg=AppStyle.BUTTON_HOVER))
        back_btn.bind('<Leave>', lambda e: back_btn.config(bg=AppStyle.HEADER_COLOR))

        # Кнопка обновления
        refresh_btn = tk.Button(header_frame, text="🔄 ОБНОВИТЬ",
                                bg=AppStyle.SUCCESS_COLOR, fg='white',
                                font=AppStyle.NORMAL_FONT, relief='flat',
                                cursor='hand2', command=self.refresh_charts)
        refresh_btn.pack(side=tk.RIGHT, padx=(10, 10))
        refresh_btn.bind('<Enter>', lambda e: refresh_btn.config(bg='#27ae60'))
        refresh_btn.bind('<Leave>', lambda e: refresh_btn.config(bg=AppStyle.SUCCESS_COLOR))

        # Карточка с диаграммами
        card_frame = ttk.Frame(main_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.BOTH, expand=True)

        inner_frame = ttk.Frame(card_frame, padding="15")
        inner_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем вкладки для разных диаграмм
        self.notebook = ttk.Notebook(inner_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Вкладка 1: Воронка продаж
        self.funnel_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.funnel_frame, text="Воронка продаж")

        # Вкладка 2: Статусы сделок
        self.deal_status_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.deal_status_frame, text="Статусы сделок")

        # Вкладка 3: Сделки по менеджерам
        self.manager_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.manager_frame, text="Сделки по менеджерам")

        # Вкладка 4: Каналы обращений
        self.channel_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.channel_frame, text="Каналы обращений")

        # Загружаем данные для всех диаграмм
        self.load_all_charts()

    def load_all_charts(self):
        self.load_funnel_chart()
        self.load_deal_status_chart()
        self.load_manager_chart()
        self.load_channel_chart()

    def refresh_charts(self):
        # Очищаем фреймы
        for widget in self.funnel_frame.winfo_children():
            widget.destroy()
        for widget in self.deal_status_frame.winfo_children():
            widget.destroy()
        for widget in self.manager_frame.winfo_children():
            widget.destroy()
        for widget in self.channel_frame.winfo_children():
            widget.destroy()

        # Загружаем новые диаграммы
        self.load_all_charts()

    def load_funnel_chart(self):
        # Данные для воронки продаж
        stages_data = self.app.db.fetch_all('''
                                            SELECT stage, COUNT(*) as count
                                            FROM Deal
                                            GROUP BY stage
                                            ORDER BY
                                                CASE stage
                                                WHEN 'Выставление КП' THEN 1
                                                WHEN 'Переговоры' THEN 2
                                                WHEN 'Закрытие' THEN 3
                                                ELSE 4
                                            END
                                            ''')

        if not stages_data:
            stages = ['Выставление КП', 'Переговоры', 'Закрытие']
            counts = [0, 0, 0]
        else:
            stages = [row[0] for row in stages_data]
            counts = [row[1] for row in stages_data]

        # Создаем фигуру
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax.set_facecolor('#f8f9fa')

        # Цвета для этапов
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']

        # Столбчатая диаграмма (воронка)
        bars = ax.bar(stages, counts, color=colors[:len(stages)], edgecolor='white', linewidth=2)

        # Добавляем подписи
        ax.set_title('Воронка продаж по этапам', fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Этап сделки', fontsize=12, labelpad=10)
        ax.set_ylabel('Количество сделок', fontsize=12, labelpad=10)

        # Добавляем значения на столбцы
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                    f'{count}', ha='center', va='bottom', fontweight='bold', fontsize=12)

        # Добавляем проценты для конверсии
        if counts and sum(counts) > 0:
            for i in range(1, len(counts)):
                if counts[i - 1] > 0:
                    conversion = (counts[i] / counts[i - 1]) * 100
                    ax.annotate(f'↓ {conversion:.1f}%',
                                xy=(i - 0.5, (counts[i - 1] + counts[i]) / 2),
                                xytext=(i - 0.5, (counts[i - 1] + counts[i]) / 2 + 0.5),
                                ha='center', fontsize=11, color='green',
                                bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.8))

        plt.tight_layout()

        # Встраиваем в tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.funnel_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_deal_status_chart(self):
        # Данные по статусам сделок
        status_data = self.app.db.fetch_all('''
                                            SELECT status, COUNT(*) as count
                                            FROM Deal
                                            GROUP BY status
                                            ''')

        if not status_data:
            statuses = ['Успешно', 'Неуспешно', 'В работе']
            counts = [0, 0, 0]
        else:
            statuses = [row[0] for row in status_data]
            counts = [row[1] for row in status_data]

        # Цвета для статусов
        colors = {'Успешно': '#2ECC71', 'Неуспешно': '#E74C3C', 'В работе': '#3498DB'}
        bar_colors = [colors.get(status, '#95A5A6') for status in statuses]

        # Создаем фигуру с двумя подграфиками
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax1.set_facecolor('#f8f9fa')
        ax2.set_facecolor('#f8f9fa')

        # Столбчатая диаграмма
        bars = ax1.bar(statuses, counts, color=bar_colors, edgecolor='white', linewidth=2)
        ax1.set_title('Статусы сделок', fontsize=14, fontweight='bold', pad=10)
        ax1.set_xlabel('Статус', fontsize=12)
        ax1.set_ylabel('Количество', fontsize=12)

        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                     f'{count}', ha='center', va='bottom', fontweight='bold', fontsize=11)

        # Круговая диаграмма
        if sum(counts) > 0:
            wedges, texts, autotexts = ax2.pie(counts, labels=statuses, autopct='%1.1f%%',
                                               colors=bar_colors, startangle=90,
                                               textprops={'fontsize': 11, 'fontweight': 'bold'})
            ax2.set_title('Распределение по статусам', fontsize=14, fontweight='bold', pad=10)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
        else:
            ax2.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                     transform=ax2.transAxes, fontsize=14)
            ax2.set_title('Распределение по статусам', fontsize=14, fontweight='bold', pad=10)

        plt.tight_layout()

        # Встраиваем в tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.deal_status_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_manager_chart(self):
        # Данные по сделкам менеджеров
        manager_data = self.app.db.fetch_all('''
                                             SELECT u.full_name,
                                                    COUNT(d.id_deal)                                             as deal_count,
                                                    SUM(CASE WHEN d.status = 'Успешно' THEN d.amount ELSE 0 END) as success_sum
                                             FROM Users u
                                                      LEFT JOIN Deal d ON u.id_user = d.id_user
                                             WHERE u.role IN ('Менеджер', 'Администратор')
                                             GROUP BY u.id_user, u.full_name
                                             ORDER BY deal_count DESC LIMIT 8
                                             ''')

        if not manager_data:
            names = ['Нет данных']
            deal_counts = [0]
            success_sums = [0]
        else:
            names = [row[0] for row in manager_data]
            deal_counts = [row[1] for row in manager_data]
            success_sums = [row[2] if row[2] else 0 for row in manager_data]

        # Создаем фигуру
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax1.set_facecolor('#f8f9fa')
        ax2.set_facecolor('#f8f9fa')

        # Количество сделок по менеджерам
        x = range(len(names))
        bars1 = ax1.bar(x, deal_counts, color='#3498DB', edgecolor='white', linewidth=2, alpha=0.8)
        ax1.set_title('Количество сделок по менеджерам', fontsize=14, fontweight='bold', pad=10)
        ax1.set_xlabel('Менеджер', fontsize=12)
        ax1.set_ylabel('Количество сделок', fontsize=12)
        ax1.set_xticks(x)
        ax1.set_xticklabels(names, rotation=45, ha='right', fontsize=10)

        for bar, count in zip(bars1, deal_counts):
            height = bar.get_height()
            if height > 0:
                ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                         f'{count}', ha='center', va='bottom', fontweight='bold', fontsize=11)

        # Сумма успешных сделок
        bars2 = ax2.bar(x, success_sums, color='#2ECC71', edgecolor='white', linewidth=2, alpha=0.8)
        ax2.set_title('Сумма успешных сделок', fontsize=14, fontweight='bold', pad=10)
        ax2.set_xlabel('Менеджер', fontsize=12)
        ax2.set_ylabel('Сумма (руб.)', fontsize=12)
        ax2.set_xticks(x)
        ax2.set_xticklabels(names, rotation=45, ha='right', fontsize=10)

        # Форматируем сумму
        for bar, amount in zip(bars2, success_sums):
            if amount > 0:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width() / 2., height + (height * 0.02),
                         f'{amount / 1000:.0f}K', ha='center', va='bottom', fontweight='bold', fontsize=11)

        plt.tight_layout()

        # Встраиваем в tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.manager_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_channel_chart(self):
        # Данные по каналам обращений
        channel_data = self.app.db.fetch_all('''
                                             SELECT channel, COUNT(*) as count
                                             FROM Request
                                             GROUP BY channel
                                             ''')

        if not channel_data:
            channels = ['Телефон', 'e-mail', 'сайт']
            counts = [0, 0, 0]
        else:
            channels = [row[0] for row in channel_data]
            counts = [row[1] for row in channel_data]

        # Цвета для каналов
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#F9C74F']

        # Создаем фигуру с двумя подграфиками
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        fig.patch.set_facecolor('#f8f9fa')
        ax1.set_facecolor('#f8f9fa')
        ax2.set_facecolor('#f8f9fa')

        # Столбчатая диаграмма
        bars = ax1.bar(channels, counts, color=colors[:len(channels)], edgecolor='white', linewidth=2)
        ax1.set_title('Обращения по каналам', fontsize=14, fontweight='bold', pad=10)
        ax1.set_xlabel('Канал', fontsize=12)
        ax1.set_ylabel('Количество', fontsize=12)

        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.1,
                     f'{count}', ha='center', va='bottom', fontweight='bold', fontsize=11)

        # Круговая диаграмма
        if sum(counts) > 0:
            wedges, texts, autotexts = ax2.pie(counts, labels=channels, autopct='%1.1f%%',
                                               colors=colors[:len(channels)], startangle=90,
                                               textprops={'fontsize': 11, 'fontweight': 'bold'})
            ax2.set_title('Распределение по каналам', fontsize=14, fontweight='bold', pad=10)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(11)
        else:
            ax2.text(0.5, 0.5, 'Нет данных', ha='center', va='center',
                     transform=ax2.transAxes, fontsize=14)
            ax2.set_title('Распределение по каналам', fontsize=14, fontweight='bold', pad=10)

        plt.tight_layout()

        # Встраиваем в tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.channel_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def back(self):
        self.app.show_personal_cabinet()


# ==================== ОКНО ДОБАВЛЕНИЯ ЗАПИСИ ====================
class AddRecordWindow:
    def __init__(self, root, app, table_type):
        self.root = root
        self.app = app
        self.table_type = table_type
        self.create_widgets()

    def create_widgets(self):
        self.root.title(f"Добавление {self.get_table_name()}")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        self.root.transient(self.app.root)
        self.root.grab_set()

        # Центрируем окно
        self.center_window()

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        ttk.Label(main_frame, text=f"Добавление {self.get_table_name()}",
                  style='Header.TLabel').pack(pady=(0, 20))

        # Карточка с формой
        card_frame = ttk.Frame(main_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.BOTH, expand=True)

        form_frame = ttk.Frame(card_frame, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)

        self.fields = {}
        field_configs = self.get_field_configs()

        for field_name, config in field_configs.items():
            field_container = ttk.Frame(form_frame)
            field_container.pack(fill=tk.X, pady=8)

            ttk.Label(field_container, text=config['label'],
                      font=('Segoe UI', 11, 'bold'), width=15).pack(anchor='w')

            if config['type'] == 'entry':
                widget = ttk.Entry(field_container, font=AppStyle.NORMAL_FONT)
                widget.pack(fill=tk.X, pady=(5, 0))
            elif config['type'] == 'combobox':
                widget = ttk.Combobox(field_container, values=config['values'],
                                      font=AppStyle.NORMAL_FONT, state='readonly')
                widget.pack(fill=tk.X, pady=(5, 0))
                if config['values']:
                    widget.set(config['values'][0])
            elif config['type'] == 'text':
                widget = tk.Text(field_container, height=4, font=AppStyle.NORMAL_FONT,
                                 relief='solid', borderwidth=1)
                widget.pack(fill=tk.X, pady=(5, 0))
            elif config['type'] == 'date':
                widget = ttk.Entry(field_container, font=AppStyle.NORMAL_FONT)
                widget.insert(0, datetime.now().strftime('%Y-%m-%d'))
                widget.pack(fill=tk.X, pady=(5, 0))

            self.fields[field_name] = widget

        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        save_btn = tk.Button(button_frame, text="💾 СОХРАНИТЬ",
                             bg=AppStyle.SUCCESS_COLOR, fg='white',
                             font=('Segoe UI', 11, 'bold'),
                             relief='flat', cursor='hand2',
                             command=self.save)
        save_btn.pack(side=tk.RIGHT, padx=(10, 0))
        save_btn.bind('<Enter>', lambda e: save_btn.config(bg='#27ae60'))
        save_btn.bind('<Leave>', lambda e: save_btn.config(bg=AppStyle.SUCCESS_COLOR))

        cancel_btn = tk.Button(button_frame, text="❌ ОТМЕНА",
                               bg=AppStyle.WARNING_COLOR, fg='white',
                               font=('Segoe UI', 11, 'bold'),
                               relief='flat', cursor='hand2',
                               command=self.cancel)
        cancel_btn.pack(side=tk.RIGHT)
        cancel_btn.bind('<Enter>', lambda e: cancel_btn.config(bg='#c0392b'))
        cancel_btn.bind('<Leave>', lambda e: cancel_btn.config(bg=AppStyle.WARNING_COLOR))

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def get_table_name(self):
        names = {
            'clients': 'клиента',
            'deals': 'сделки',
            'requests': 'обращения',
            'users': 'пользователя'
        }
        return names.get(self.table_type, 'записи')

    def get_field_configs(self):
        configs = {
            'clients': {
                'name': {'label': 'Имя/Компания:', 'type': 'entry'},
                'contacts': {'label': 'Контакты:', 'type': 'text'},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Потенциальный', 'Текущий', 'Архив']}
            },
            'deals': {
                'client': {'label': 'Клиент:', 'type': 'combobox',
                           'values': self.get_clients()},
                'amount': {'label': 'Сумма:', 'type': 'entry'},
                'stage': {'label': 'Этап:', 'type': 'combobox',
                          'values': ['Выставление КП', 'Переговоры', 'Закрытие']},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Успешно', 'Неуспешно', 'В работе']}
            },
            'requests': {
                'client': {'label': 'Клиент:', 'type': 'combobox',
                           'values': self.get_clients()},
                'channel': {'label': 'Канал:', 'type': 'combobox',
                            'values': ['Телефон', 'e-mail', 'сайт']},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Новое', 'В работе', 'Закрыто']},
                'description': {'label': 'Описание:', 'type': 'text'},
                'date': {'label': 'Дата:', 'type': 'date'}
            },
            'users': {
                'full_name': {'label': 'ФИО:', 'type': 'entry'},
                'login': {'label': 'Логин:', 'type': 'entry'},
                'password': {'label': 'Пароль:', 'type': 'entry'},
                'role': {'label': 'Роль:', 'type': 'combobox',
                         'values': ['Администратор', 'Менеджер', 'Руководитель', 'Поддержка']}
            }
        }
        return configs.get(self.table_type, {})

    def get_clients(self):
        clients = self.app.db.fetch_all("SELECT name FROM Client")
        return [client[0] for client in clients]

    def save(self):
        try:
            values = {}
            for field_name, widget in self.fields.items():
                if isinstance(widget, ttk.Combobox):
                    values[field_name] = widget.get()
                elif isinstance(widget, ttk.Entry):
                    values[field_name] = widget.get()
                elif isinstance(widget, tk.Text):
                    values[field_name] = widget.get('1.0', tk.END).strip()

            # Валидация
            if not self.validate_data(values):
                return

            # Сохранение в БД
            if self.save_to_db(values):
                messagebox.showinfo("Успех", "Запись успешно добавлена")
                self.root.destroy()
                self.app.refresh_current_window()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")

    def validate_data(self, values):
        required_fields = {
            'clients': ['name', 'contacts'],
            'deals': ['client', 'amount', 'stage', 'status'],
            'requests': ['client', 'channel', 'status', 'description', 'date'],
            'users': ['full_name', 'login', 'password', 'role']
        }

        for field in required_fields.get(self.table_type, []):
            if not values.get(field):
                messagebox.showerror("Ошибка", f"Поле '{field}' обязательно для заполнения")
                return False

        if self.table_type == 'deals':
            try:
                int(values['amount'])
            except ValueError:
                messagebox.showerror("Ошибка", "Сумма должна быть числом")
                return False

        return True

    def save_to_db(self, values):
        if self.table_type == 'clients':
            query = "INSERT INTO Client (name, contacts, status) VALUES (?, ?, ?)"
            params = (values['name'], values['contacts'], values.get('status', 'Потенциальный'))

        elif self.table_type == 'deals':
            # Получаем ID клиента по имени
            client_name = values['client']
            client_data = self.app.db.fetch_one("SELECT id_client FROM Client WHERE name = ?", (client_name,))
            if not client_data:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return False
            client_id = client_data[0]

            query = """INSERT INTO Deal (id_client, id_user, amount, stage, status, date)
                       VALUES (?, ?, ?, ?, ?, ?)"""
            params = (client_id, self.app.current_user['id'], int(values['amount']),
                      values['stage'], values['status'], datetime.now().strftime('%Y-%m-%d'))

        elif self.table_type == 'requests':
            # Получаем ID клиента по имени
            client_name = values['client']
            client_data = self.app.db.fetch_one("SELECT id_client FROM Client WHERE name = ?", (client_name,))
            if not client_data:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return False
            client_id = client_data[0]

            query = """INSERT INTO Request (id_client, id_user, channel, status, description, date)
                       VALUES (?, ?, ?, ?, ?, ?)"""
            params = (client_id, self.app.current_user['id'], values['channel'],
                      values['status'], values['description'], values['date'])

        elif self.table_type == 'users':
            hashed_password = self.app.db.hash_password(values['password'])
            query = "INSERT INTO Users (full_name, login, password, role) VALUES (?, ?, ?, ?)"
            params = (values['full_name'], values['login'], hashed_password, values['role'])

        else:
            return False

        return self.app.db.execute_query(query, params)

    def cancel(self):
        self.root.destroy()


# ==================== ОКНО РЕДАКТИРОВАНИЯ ЗАПИСИ ====================
class EditRecordWindow:
    def __init__(self, root, app, table_type, record_id):
        self.root = root
        self.app = app
        self.table_type = table_type
        self.record_id = record_id
        self.create_widgets()
        self.load_data()

    def create_widgets(self):
        self.root.title(f"Редактирование {self.get_table_name()}")
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        self.root.transient(self.app.root)
        self.root.grab_set()

        # Центрируем окно
        self.center_window()

        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Заголовок
        ttk.Label(main_frame, text=f"Редактирование {self.get_table_name()}",
                  style='Header.TLabel').pack(pady=(0, 20))

        # Карточка с формой
        card_frame = ttk.Frame(main_frame, style='Card.TFrame')
        card_frame.pack(fill=tk.BOTH, expand=True)

        form_frame = ttk.Frame(card_frame, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)

        self.fields = {}
        field_configs = self.get_field_configs()

        for field_name, config in field_configs.items():
            field_container = ttk.Frame(form_frame)
            field_container.pack(fill=tk.X, pady=8)

            ttk.Label(field_container, text=config['label'],
                      font=('Segoe UI', 11, 'bold'), width=15).pack(anchor='w')

            if config['type'] == 'entry':
                widget = ttk.Entry(field_container, font=AppStyle.NORMAL_FONT)
                widget.pack(fill=tk.X, pady=(5, 0))
            elif config['type'] == 'combobox':
                widget = ttk.Combobox(field_container, values=config['values'],
                                      font=AppStyle.NORMAL_FONT, state='readonly')
                widget.pack(fill=tk.X, pady=(5, 0))
            elif config['type'] == 'text':
                widget = tk.Text(field_container, height=4, font=AppStyle.NORMAL_FONT,
                                 relief='solid', borderwidth=1)
                widget.pack(fill=tk.X, pady=(5, 0))

            self.fields[field_name] = widget

        # Кнопки
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill=tk.X, pady=(20, 0))

        save_btn = tk.Button(button_frame, text="💾 СОХРАНИТЬ",
                             bg=AppStyle.SUCCESS_COLOR, fg='white',
                             font=('Segoe UI', 11, 'bold'),
                             relief='flat', cursor='hand2',
                             command=self.save)
        save_btn.pack(side=tk.RIGHT, padx=(10, 0))
        save_btn.bind('<Enter>', lambda e: save_btn.config(bg='#27ae60'))
        save_btn.bind('<Leave>', lambda e: save_btn.config(bg=AppStyle.SUCCESS_COLOR))

        cancel_btn = tk.Button(button_frame, text="❌ ОТМЕНА",
                               bg=AppStyle.WARNING_COLOR, fg='white',
                               font=('Segoe UI', 11, 'bold'),
                               relief='flat', cursor='hand2',
                               command=self.cancel)
        cancel_btn.pack(side=tk.RIGHT)
        cancel_btn.bind('<Enter>', lambda e: cancel_btn.config(bg='#c0392b'))
        cancel_btn.bind('<Leave>', lambda e: cancel_btn.config(bg=AppStyle.WARNING_COLOR))

    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def get_table_name(self):
        names = {
            'clients': 'клиента',
            'deals': 'сделки',
            'requests': 'обращения',
            'users': 'пользователя'
        }
        return names.get(self.table_type, 'записи')

    def get_field_configs(self):
        configs = {
            'clients': {
                'name': {'label': 'Имя/Компания:', 'type': 'entry'},
                'contacts': {'label': 'Контакты:', 'type': 'text'},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Потенциальный', 'Текущий', 'Архив']}
            },
            'deals': {
                'client': {'label': 'Клиент:', 'type': 'combobox',
                           'values': self.get_clients()},
                'amount': {'label': 'Сумма:', 'type': 'entry'},
                'stage': {'label': 'Этап:', 'type': 'combobox',
                          'values': ['Выставление КП', 'Переговоры', 'Закрытие']},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Успешно', 'Неуспешно', 'В работе']}
            },
            'requests': {
                'client': {'label': 'Клиент:', 'type': 'combobox',
                           'values': self.get_clients()},
                'channel': {'label': 'Канал:', 'type': 'combobox',
                            'values': ['Телефон', 'e-mail', 'сайт']},
                'status': {'label': 'Статус:', 'type': 'combobox',
                           'values': ['Новое', 'В работе', 'Закрыто']},
                'description': {'label': 'Описание:', 'type': 'text'}
            },
            'users': {
                'full_name': {'label': 'ФИО:', 'type': 'entry'},
                'login': {'label': 'Логин:', 'type': 'entry'},
                'password': {'label': 'Пароль:', 'type': 'entry'},
                'role': {'label': 'Роль:', 'type': 'combobox',
                         'values': ['Администратор', 'Менеджер', 'Руководитель', 'Поддержка']}
            }
        }
        return configs.get(self.table_type, {})

    def get_clients(self):
        clients = self.app.db.fetch_all("SELECT name FROM Client")
        return [client[0] for client in clients]

    def load_data(self):
        query, params = self.get_select_query()
        data = self.app.db.fetch_one(query, params)

        if data:
            if self.table_type == 'deals':
                # Для сделок нужно получить имя клиента
                client_id = data[0]
                client_data = self.app.db.fetch_one("SELECT name FROM Client WHERE id_client = ?", (client_id,))
                if client_data:
                    data = (client_data[0],) + data[1:]
            elif self.table_type == 'requests':
                # Для обращений нужно получить имя клиента
                client_id = data[0]
                client_data = self.app.db.fetch_one("SELECT name FROM Client WHERE id_client = ?", (client_id,))
                if client_data:
                    data = (client_data[0],) + data[1:]

            field_names = list(self.fields.keys())
            for i, field_name in enumerate(field_names):
                if i < len(data):
                    widget = self.fields[field_name]
                    value = str(data[i]) if data[i] is not None else ""

                    if isinstance(widget, ttk.Combobox):
                        widget.set(value)
                    elif isinstance(widget, ttk.Entry):
                        widget.delete(0, tk.END)
                        widget.insert(0, value)
                    elif isinstance(widget, tk.Text):
                        widget.delete('1.0', tk.END)
                        widget.insert('1.0', value)

    def get_select_query(self):
        queries = {
            'clients': ("SELECT name, contacts, status FROM Client WHERE id_client = ?", (self.record_id,)),
            'deals': ("SELECT id_client, amount, stage, status FROM Deal WHERE id_deal = ?", (self.record_id,)),
            'requests': ("SELECT id_client, channel, status, description FROM Request WHERE id_request = ?",
                         (self.record_id,)),
            'users': ("SELECT full_name, login, role FROM Users WHERE id_user = ?", (self.record_id,))
        }
        return queries.get(self.table_type, ("", ()))

    def save(self):
        try:
            values = {}
            for field_name, widget in self.fields.items():
                if isinstance(widget, ttk.Combobox):
                    values[field_name] = widget.get()
                elif isinstance(widget, ttk.Entry):
                    values[field_name] = widget.get()
                elif isinstance(widget, tk.Text):
                    values[field_name] = widget.get('1.0', tk.END).strip()

            # Валидация
            if not self.validate_data(values):
                return

            # Сохранение в БД
            if self.update_db(values):
                messagebox.showinfo("Успех", "Запись успешно обновлена")
                self.root.destroy()
                self.app.refresh_current_window()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при сохранении: {str(e)}")

    def validate_data(self, values):
        required_fields = {
            'clients': ['name', 'contacts'],
            'deals': ['client', 'amount', 'stage', 'status'],
            'requests': ['client', 'channel', 'status', 'description'],
            'users': ['full_name', 'login', 'role']
        }

        for field in required_fields.get(self.table_type, []):
            if not values.get(field):
                messagebox.showerror("Ошибка", f"Поле '{field}' обязательно для заполнения")
                return False

        if self.table_type == 'deals':
            try:
                int(values['amount'])
            except ValueError:
                messagebox.showerror("Ошибка", "Сумма должна быть числом")
                return False

        return True

    def update_db(self, values):
        if self.table_type == 'clients':
            query = "UPDATE Client SET name = ?, contacts = ?, status = ? WHERE id_client = ?"
            params = (values['name'], values['contacts'], values.get('status', 'Потенциальный'), self.record_id)

        elif self.table_type == 'deals':
            # Получаем ID клиента по имени
            client_name = values['client']
            client_data = self.app.db.fetch_one("SELECT id_client FROM Client WHERE name = ?", (client_name,))
            if not client_data:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return False
            client_id = client_data[0]

            query = "UPDATE Deal SET id_client = ?, amount = ?, stage = ?, status = ? WHERE id_deal = ?"
            params = (client_id, int(values['amount']), values['stage'], values['status'], self.record_id)

        elif self.table_type == 'requests':
            # Получаем ID клиента по имени
            client_name = values['client']
            client_data = self.app.db.fetch_one("SELECT id_client FROM Client WHERE name = ?", (client_name,))
            if not client_data:
                messagebox.showerror("Ошибка", "Клиент не найден")
                return False
            client_id = client_data[0]

            query = "UPDATE Request SET id_client = ?, channel = ?, status = ?, description = ? WHERE id_request = ?"
            params = (client_id, values['channel'], values['status'], values['description'], self.record_id)

        elif self.table_type == 'users':
            if values.get('password'):
                hashed_password = self.app.db.hash_password(values['password'])
                query = "UPDATE Users SET full_name = ?, login = ?, password = ?, role = ? WHERE id_user = ?"
                params = (values['full_name'], values['login'], hashed_password, values['role'], self.record_id)
            else:
                query = "UPDATE Users SET full_name = ?, login = ?, role = ? WHERE id_user = ?"
                params = (values['full_name'], values['login'], values['role'], self.record_id)

        else:
            return False

        return self.app.db.execute_query(query, params)

    def cancel(self):
        self.root.destroy()


# ==================== ГЛАВНЫЙ КЛАСС ПРИЛОЖЕНИЯ ====================
class Application:
    def __init__(self, root):
        self.root = root
        # Применяем стили
        AppStyle.apply_style()
        self.root.configure(bg=AppStyle.BG_COLOR)

        self.db = Database()
        self.current_user = None
        self.current_window = None
        self.show_auth_window()

    def show_auth_window(self):
        self.clear_window()
        self.current_window = AuthWindow(self.root, self)

    def show_personal_cabinet(self):
        self.clear_window()
        self.current_window = PersonalCabinet(self.root, self)

    def show_table_window(self, table_type):
        self.clear_window()
        self.current_window = BaseTableWindow(self.root, self, table_type)

    def show_client_card(self, client_id):
        window = tk.Toplevel(self.root)
        window.configure(bg=AppStyle.BG_COLOR)
        ClientCardWindow(window, self, client_id)

    def show_deal_card(self, deal_id):
        window = tk.Toplevel(self.root)
        window.configure(bg=AppStyle.BG_COLOR)
        DealCardWindow(window, self, deal_id)

    def show_request_card(self, request_id):
        window = tk.Toplevel(self.root)
        window.configure(bg=AppStyle.BG_COLOR)
        RequestCardWindow(window, self, request_id)

    def show_add_record_window(self, table_type):
        window = tk.Toplevel(self.root)
        window.configure(bg=AppStyle.BG_COLOR)
        AddRecordWindow(window, self, table_type)

    def show_edit_record_window(self, table_type, record_id):
        window = tk.Toplevel(self.root)
        window.configure(bg=AppStyle.BG_COLOR)
        EditRecordWindow(window, self, table_type, record_id)

    def show_reports_window(self):
        self.clear_window()
        self.current_window = ReportsWindow(self.root, self)

    def show_charts_window(self):
        self.clear_window()
        self.current_window = ChartsWindow(self.root, self)

    def refresh_current_window(self):
        if hasattr(self.current_window, 'load_data'):
            self.current_window.load_data()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()


# ==================== ЗАПУСК ПРИЛОЖЕНИЯ ====================
def main():
    root = tk.Tk()
    root.configure(bg=AppStyle.BG_COLOR)
    app = Application(root)
    root.mainloop()


if __name__ == "__main__":
    main()
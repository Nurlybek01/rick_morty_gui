from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTabWidget, QLineEdit, QMessageBox, QListWidget, QTextEdit, QScrollArea, QTableWidget, QTableWidgetItem, QComboBox, QTextBrowser)
from PyQt6.QtCore import Qt
import json


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rick and Morty")
        self.setMinimumSize(800, 600)
        self.current_random_character = None
        self.current_character = None
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        title_label = QLabel("Rick and Morty")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin: 20px")
        main_layout.addWidget(title_label)

        self.tab_widget = QTabWidget(self)
        main_layout.addWidget(self.tab_widget)

        self.create_main_menu_tab()
        self.create_character_search_tab()
        self.create_episode_search_tab()
        self.create_location_search_tab()
        self.create_random_character_tab()
        self.create_episodes_list_tab()
        self.create_encyclopedia_tab()
        self.create_history_tab()

    def create_main_menu_tab(self):
        """вкладка с главным меню"""
        menu_widget = QWidget()
        layout = QVBoxLayout(menu_widget)

        buttons_info = [
            ("🔍 Найти персонажа", self.show_character_search),
            ("🎬 Найти эпизод", self.show_episode_search),
            ("🌍 Найти локацию", self.show_location_search),
            ("🎲 Случайный персонаж", self.show_random_character),
            ("📺 Список всех эпизодов", self.show_episodes_list),
            ("📚 Энциклопедия", self.show_encyclopedia),
            ("📋 История действий", self.show_history),
            ("🚪 Выход", self.close)
        ]

        for text, slot in buttons_info:
            button = QPushButton(text)
            button.setMinimumHeight(40)
            button.clicked.connect(slot)
            layout.addWidget(button)

        layout.addStretch()
        self.tab_widget.addTab(menu_widget, "Главное меню")

    def create_character_search_tab(self):
        """Вкладка поиска персонажа"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title_label = QLabel("🔍 Поиск персонажа")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        search_layout = QHBoxLayout()
        self.character_search_input = QLineEdit()
        self.character_search_input.setPlaceholderText("Введите имя персонажа...")
        self.character_search_input.returnPressed.connect(self.search_character)

        search_button = QPushButton("Найти")
        search_button.clicked.connect(self.search_character)

        search_layout.addWidget(self.character_search_input)
        search_layout.addWidget(search_button)
        layout.addLayout(search_layout)

        # отображение результатов
        self.character_result_label = QLabel("Введите имя персонажа для поиска")
        self.character_result_label.setWordWrap(True)
        self.character_result_label.setStyleSheet("""
            margin: 15px; 
            padding: 15px; 
            border: 2px solid #4CAF50;
            border-radius: 8px;
            background-color: white;
            font-size: 14px;
            min-height: 180px;
        """)
        layout.addWidget(self.character_result_label)

        # кнопка добавления в энциклопедию
        self.add_to_encyclopedia_btn = QPushButton("📚 Добавить в энциклопедию")
        self.add_to_encyclopedia_btn.clicked.connect(self.add_character_to_encyclopedia)
        self.add_to_encyclopedia_btn.setEnabled(False)
        layout.addWidget(self.add_to_encyclopedia_btn)

        layout.addStretch()
        self.tab_widget.addTab(widget, "Поиск персонажа")

    def search_character(self):
        """Поиск персонажа по имени"""
        character_name = self.character_search_input.text().strip()

        if not character_name:
            self.character_result_label.setText("❌ Введите имя персонажа для поиска")
            self.add_to_encyclopedia_btn.setEnabled(False)
            return

        # Показываем сообщение о загрузке
        self.character_result_label.setText("🔍 Поиск персонажа...")

        try:
            from api import find_character, character_details

            # Выполняем поиск
            data = find_character(character_name)

            if data and 'results' in data and data['results']:
                character_data = data['results'][0]
                details = character_details(character_data)

                # Сохраняем текущего персонажа
                self.current_character = details

                # Простой текст без HTML
                result_text = f"""🎭 {details['name']}

    Статус: {details['status']}
    Вид: {details['species']}
    Локация: {details['location']}
    Эпизодов: {details['episode_count']}"""

                self.character_result_label.setText(result_text)
                self.add_to_encyclopedia_btn.setEnabled(True)

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Поиск персонажа", f"Найден: {details['name']}")

            else:
                self.character_result_label.setText(f"❌ Персонаж '{character_name}' не найден")
                self.add_to_encyclopedia_btn.setEnabled(False)
                self.current_character = None

        except ImportError as e:
            self.character_result_label.setText("❌ Ошибка: модуль API не найден")
            print(f"Import error: {e}")
        except Exception as e:
            self.character_result_label.setText("❌ Ошибка при поиске персонажа")
            print(f"Search error: {e}")

    def add_character_to_encyclopedia(self):
        """Добавление текущего персонажа в энциклопедию"""
        if not self.current_character:
            return

        try:
            from storage import load_encyclopedia, save_encyclopedia, add_to_history

            # Загружаем текущую энциклопедию
            encyclopedia = load_encyclopedia()

            character_name = self.current_character['name']

            # Проверяем, нет ли уже такого персонажа
            if character_name in encyclopedia:
                reply = QMessageBox.question(
                    self,
                    "Подтверждение",
                    f"Персонаж '{character_name}' уже есть в энциклопедии. Заменить?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.No:
                    return

            # Добавляем персонажа
            encyclopedia[character_name] = self.current_character

            # Сохраняем энциклопедию
            if save_encyclopedia(encyclopedia):
                QMessageBox.information(
                    self,
                    "Успех",
                    f"Персонаж '{character_name}' добавлен в энциклопедию!"
                )
                add_to_history("Добавление в энциклопедию", character_name)
            else:
                QMessageBox.warning(
                    self,
                    "Ошибка",
                    "Не удалось сохранить персонажа в энциклопедию"
                )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при добавлении в энциклопедию: {e}")

    def create_episode_search_tab(self):
        """Вкладка поиска эпизода"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Заголовок
        title_label = QLabel("🎬 Поиск эпизода")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        # Поле ввода и кнопка поиска
        search_layout = QHBoxLayout()
        self.episode_search_input = QLineEdit()
        self.episode_search_input.setPlaceholderText("Введите номер эпизода (1-51)...")
        self.episode_search_input.returnPressed.connect(self.search_episode)

        search_button = QPushButton("Найти эпизод")
        search_button.clicked.connect(self.search_episode)

        search_layout.addWidget(self.episode_search_input)
        search_layout.addWidget(search_button)
        layout.addLayout(search_layout)

        # Подсказка
        hint_label = QLabel("💡 Можно вводить номер (1)")
        hint_label.setStyleSheet("font-size: 12px; color: #666; margin: 5px;")
        layout.addWidget(hint_label)

        # Область для отображения результатов
        self.episode_result_label = QLabel("Введите номер эпизода для поиска")
        self.episode_result_label.setWordWrap(True)
        self.episode_result_label.setStyleSheet("margin: 20px; padding: 10px; border: 1px solid #ccc;")
        layout.addWidget(self.episode_result_label)

        # Список персонажей
        self.episode_characters_label = QLabel("")
        self.episode_characters_label.setWordWrap(True)
        self.episode_characters_label.setStyleSheet(
            "margin: 10px; padding: 10px; border: 1px solid #eee; background-color: #5CAD4A;")
        layout.addWidget(self.episode_characters_label)

        layout.addStretch()
        self.tab_widget.addTab(widget, "Поиск эпизода")

    def search_episode(self):
        """Поиск эпизода по номеру"""
        episode_input = self.episode_search_input.text().strip()

        if not episode_input:
            self.episode_result_label.setText("❌ Введите номер эпизода для поиска")
            self.episode_characters_label.setText("")
            return

        # Показываем сообщение о загрузке
        self.episode_result_label.setText("🔍 Поиск эпизода...")
        self.episode_characters_label.setText("")

        try:
            from api import get_episode

            # Выполняем поиск эпизода
            data = get_episode(episode_input)

            if data and 'error' not in data:
                # Извлекаем информацию об эпизоде
                episode_name = data.get('name', 'N/A')
                episode_code = data.get('episode', 'N/A')
                air_date = data.get('air_date', 'N/A')
                characters_urls = data.get('characters', [])

                # Форматируем информацию об эпизоде
                episode_info = f"""
                <h3>🎬 {episode_name}</h3>
                <b>Код эпизода:</b> {episode_code}<br>
                <b>Дата выхода:</b> {air_date}<br>
                <b>Персонажей в эпизоде:</b> {len(characters_urls)}
                """

                self.episode_result_label.setText(episode_info)

                # Получаем информацию о первых 5 персонажах
                if characters_urls:
                    self.episode_characters_label.setText("🔄 Загрузка персонажей...")

                    # Берем только первые 5 персонажей
                    first_5_urls = characters_urls[:5]
                    character_names = []

                    # Получаем имена персонажей
                    for char_url in first_5_urls:
                        try:
                            char_id = char_url.split('/')[-1]
                            from api import zapros
                            char_data = zapros(f"/character/{char_id}")
                            if char_data and 'name' in char_data:
                                character_names.append(char_data['name'])
                        except:
                            character_names.append("Неизвестный персонаж")

                    # Форматируем список персонажей
                    if character_names:
                        characters_text = "<b>📋 Первые 5 персонажей:</b><br>• " + "<br>• ".join(character_names)
                        if len(characters_urls) > 5:
                            characters_text += f"<br><i>... и еще {len(characters_urls) - 5} персонажей</i>"
                    else:
                        characters_text = "❌ Не удалось загрузить информацию о персонажах"

                    self.episode_characters_label.setText(characters_text)
                else:
                    self.episode_characters_label.setText("📭 В этом эпизоде нет персонажей")

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Поиск эпизода", f"Найден: {episode_name} ({episode_code})")

            else:
                error_msg = data.get('error', 'Эпизод не найден') if data else 'Ошибка подключения'
                self.episode_result_label.setText(f"❌ Ошибка: {error_msg}")
                self.episode_characters_label.setText("")

        except ImportError as e:
            self.episode_result_label.setText("❌ Ошибка: модуль API не найден")
            print(f"Import error: {e}")
        except Exception as e:
            self.episode_result_label.setText("❌ Ошибка при поиске эпизода")
            self.episode_characters_label.setText("")
            print(f"Search episode error: {e}")

    def create_location_search_tab(self):
        """Вкладка поиска локации"""
        # Создаем основной виджет с прокруткой
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background-color: #5CAD4A;")

        # Создаем Scroll Area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #5CAD4A;
            }
            QScrollBar:vertical {
                background: #4CAF50;
                width: 15px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #388E3C;
                border-radius: 7px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #2E7D32;
            }
        """)

        # Основной layout для контента
        main_layout = QVBoxLayout(scroll_widget)

        # Заголовок
        title_label = QLabel("🌍 Поиск локации")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px; color: white;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # Поле ввода и кнопка поиска
        search_layout = QHBoxLayout()
        self.location_search_input = QLineEdit()
        self.location_search_input.setPlaceholderText("Введите название локации...")
        self.location_search_input.returnPressed.connect(self.search_location)
        self.location_search_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                padding: 8px;
                border: 2px solid #4CAF50;
                border-radius: 4px;
                font-size: 14px;
            }
        """)

        search_button = QPushButton("Найти локацию")
        search_button.clicked.connect(self.search_location)
        search_button.setStyleSheet("""
            QPushButton {
                background-color: #FF9800;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #F57C00;
            }
        """)

        search_layout.addWidget(self.location_search_input)
        search_layout.addWidget(search_button)
        main_layout.addLayout(search_layout)

        # Подсказка
        hint_label = QLabel("💡 Примеры: Earth, Citadel of Ricks, Anatomy Park")
        hint_label.setStyleSheet("font-size: 12px; color: #E8F5E8; margin: 5px; text-align: center;")
        main_layout.addWidget(hint_label)

        # Область для отображения результатов (с фиксированной высотой)
        self.location_result_label = QLabel("Введите название локации для поиска")
        self.location_result_label.setWordWrap(True)
        self.location_result_label.setMinimumHeight(120)
        self.location_result_label.setStyleSheet("""
            QLabel {
                margin: 15px; 
                padding: 15px; 
                border: 2px solid #4CAF50;
                border-radius: 8px;
                background-color: #4CAF50;
                color: white;
                font-size: 14px;
            }
        """)
        main_layout.addWidget(self.location_result_label)

        # Список жителей (с фиксированной высотой и возможностью прокрутки)
        self.location_residents_label = QLabel("")
        self.location_residents_label.setWordWrap(True)
        self.location_residents_label.setMinimumHeight(150)
        self.location_residents_label.setStyleSheet("""
            QLabel {
                margin: 15px; 
                padding: 15px; 
                border: 2px solid #81C784;
                border-radius: 8px;
                background-color: #66BB6A;
                color: white;
                font-size: 14px;
            }
        """)
        main_layout.addWidget(self.location_residents_label)

        # Добавляем растягивающийся элемент чтобы контент был сверху
        main_layout.addStretch()

        # Устанавливаем виджет в scroll area
        scroll_area.setWidget(scroll_widget)

        # Создаем контейнер для scroll area
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.addWidget(scroll_area)
        container_layout.setContentsMargins(0, 0, 0, 0)

        self.tab_widget.addTab(container, "Поиск локации")

    def search_location(self):
        """Поиск локации по названию"""
        location_name = self.location_search_input.text().strip()

        if not location_name:
            self.location_result_label.setText("❌ Введите название локации для поиска")
            self.location_residents_label.setText("")
            return

        # Показываем сообщение о загрузке
        self.location_result_label.setText("🔍 Поиск локации...")
        self.location_residents_label.setText("")

        try:
            from api import get_location

            # Выполняем поиск локации
            data = get_location(location_name)

            if data and 'results' in data and data['results']:
                location_data = data['results'][0]

                # Извлекаем информацию о локации
                location_name = location_data.get('name', 'N/A')
                location_type = location_data.get('type', 'N/A')
                dimension = location_data.get('dimension', 'N/A')
                residents_count = len(location_data.get('residents', []))

                # Форматируем информацию о локации
                location_info = f"""
                <h3>🌍 {location_name}</h3>
                <b>Тип:</b> {location_type}<br>
                <b>Измерение:</b> {dimension}<br>
                <b>Количество жителей:</b> {residents_count}
                """

                self.location_result_label.setText(location_info)

                # Получаем информацию о первых 5 жителях
                residents_urls = location_data.get('residents', [])
                if residents_urls:
                    self.location_residents_label.setText("🔄 Загрузка жителей...")

                    # Берем только первых 5 жителей
                    first_5_urls = residents_urls[:5]
                    resident_names = []

                    # Получаем имена жителей
                    for resident_url in first_5_urls:
                        try:
                            resident_id = resident_url.split('/')[-1]
                            from api import zapros
                            resident_data = zapros(f"/character/{resident_id}")
                            if resident_data and 'name' in resident_data:
                                resident_names.append(resident_data['name'])
                            else:
                                resident_names.append("Неизвестный житель")
                        except Exception as e:
                            resident_names.append("Ошибка загрузки")
                            print(f"Error loading resident: {e}")

                    # Форматируем список жителей
                    if resident_names:
                        residents_text = "<b>👥 Первые 5 жителей:</b><br>• " + "<br>• ".join(resident_names)
                        if residents_count > 5:
                            residents_text += f"<br><i>... и еще {residents_count - 5} жителей</i>"
                    else:
                        residents_text = "❌ Не удалось загрузить информацию о жителях"

                    self.location_residents_label.setText(residents_text)
                else:
                    self.location_residents_label.setText("🏜️ На этой локации нет жителей")

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Поиск локации", f"Найдена: {location_name} ({dimension})")

            else:
                self.location_result_label.setText(f"❌ Локация '{location_name}' не найдена")
                self.location_residents_label.setText("")

        except ImportError as e:
            self.location_result_label.setText("❌ Ошибка: модуль API не найден")
            print(f"Import error: {e}")
        except Exception as e:
            self.location_result_label.setText("❌ Ошибка при поиске локации")
            self.location_residents_label.setText("")
            print(f"Search location error: {e}")

    def create_random_character_tab(self):
        """Вкладка случайного персонажа"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title_label = QLabel("🎲 Случайный персонаж")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        # Кнопка получения случайного персонажа
        random_button = QPushButton("🎲 Получить случайного персонажа")
        random_button.setMinimumHeight(40)
        random_button.clicked.connect(self.get_random_character)
        layout.addWidget(random_button)

        # Область для отображения результатов
        self.random_character_label = QLabel("Нажмите кнопку для получения случайного персонажа")
        self.random_character_label.setWordWrap(True)
        self.random_character_label.setStyleSheet("""
            margin: 15px; 
            padding: 15px; 
            border: 2px solid #4CAF50;
            border-radius: 8px;
            background-color: white;
            font-size: 14px;
            min-height: 180px;
        """)
        layout.addWidget(self.random_character_label)

        # Кнопка добавления в энциклопедию
        self.add_random_to_encyclopedia_btn = QPushButton("📚 Добавить в энциклопедию")
        self.add_random_to_encyclopedia_btn.clicked.connect(self.add_random_character_to_encyclopedia)
        self.add_random_to_encyclopedia_btn.setEnabled(False)
        layout.addWidget(self.add_random_to_encyclopedia_btn)

        layout.addStretch()
        self.tab_widget.addTab(widget, "Случайный персонаж")

        # Переменная для хранения текущего случайного персонажа
        self.current_random_character = None

    def get_random_character(self):
        """Получение случайного персонажа"""
        # Показываем сообщение о загрузке
        self.random_character_label.setText("🎲 Ищем случайного персонажа...")

        try:
            from api import get_random_character, character_details

            # Получаем случайного персонажа
            data = get_random_character()

            if data and 'error' not in data:
                details = character_details(data)

                # Сохраняем текущего персонажа
                self.current_random_character = details

                # Простой текст без HTML
                result_text = f"""🎭 {details['name']}

    Статус: {details['status']}
    Вид: {details['species']}
    Локация: {details['location']}
    Эпизодов: {details['episode_count']}
    ID персонажа: {data.get('id', 'N/A')}"""

                self.random_character_label.setText(result_text)
                self.add_random_to_encyclopedia_btn.setEnabled(True)

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Случайный персонаж", f"Получен: {details['name']}")

            else:
                error_msg = data.get('error', 'Неизвестная ошибка') if data else 'Ошибка подключения'
                self.random_character_label.setText(f"❌ Ошибка: {error_msg}")
                self.add_random_to_encyclopedia_btn.setEnabled(False)
                self.current_random_character = None

        except ImportError as e:
            self.random_character_label.setText("❌ Ошибка: модуль API не найден")
            print(f"Import error: {e}")
        except Exception as e:
            self.random_character_label.setText("❌ Ошибка при получении персонажа")
            print(f"Random character error: {e}")

    def add_random_character_to_encyclopedia(self):
        """Добавление случайного персонажа в энциклопедию"""
        if not self.current_random_character:
            return

        try:
            from storage import load_encyclopedia, save_encyclopedia, add_to_history

            # Загружаем текущую энциклопедию
            encyclopedia = load_encyclopedia()

            character_name = self.current_random_character['name']

            # Проверяем, нет ли уже такого персонажа
            if character_name in encyclopedia:
                reply = QMessageBox.question(
                    self,
                    "Подтверждение",
                    f"Персонаж '{character_name}' уже есть в энциклопедии. Заменить?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
                )
                if reply == QMessageBox.StandardButton.No:
                    return

            # Добавляем персонажа
            encyclopedia[character_name] = self.current_random_character

            # Сохраняем энциклопедию
            if save_encyclopedia(encyclopedia):
                QMessageBox.information(
                    self,
                    "Успех",
                    f"Персонаж '{character_name}' добавлен в энциклопедию!"
                )
                add_to_history("Добавление в энциклопедию", f"Случайный: {character_name}")
            else:
                QMessageBox.warning(
                    self,
                    "Ошибка",
                    "Не удалось сохранить персонажа в энциклопедию"
                )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при добавлении в энциклопедию: {e}")

    def create_episodes_list_tab(self):
        """Вкладка списка всех эпизодов"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Заголовок
        title_label = QLabel("📺 Все эпизоды Rick and Morty")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px; color: #2E7D32;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Панель управления
        control_layout = QHBoxLayout()

        # Кнопка загрузки
        load_button = QPushButton("🔄 Загрузить все эпизоды")
        load_button.clicked.connect(self.load_all_episodes)
        load_button.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)

        # Фильтр по сезонам
        filter_layout = QHBoxLayout()
        filter_label = QLabel("Сезон:")
        filter_label.setStyleSheet("font-weight: bold;")

        self.season_filter = QComboBox()
        self.season_filter.addItem("Все сезоны")
        for i in range(1, 7):  # Сезоны 1-6
            self.season_filter.addItem(f"Сезон {i}")
        self.season_filter.currentTextChanged.connect(self.filter_episodes)
        self.season_filter.setStyleSheet("padding: 6px;")

        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.season_filter)
        filter_layout.addStretch()

        control_layout.addWidget(load_button)
        control_layout.addLayout(filter_layout)
        layout.addLayout(control_layout)

        # Статус загрузки
        self.episodes_status_label = QLabel("Нажмите 'Загрузить все эпизоды' для начала")
        self.episodes_status_label.setStyleSheet("font-size: 12px; color: #666; margin: 5px;")
        layout.addWidget(self.episodes_status_label)

        # Таблица эпизодов
        self.episodes_table = QTableWidget()
        self.episodes_table.setColumnCount(4)
        self.episodes_table.setHorizontalHeaderLabels(["№", "Название", "Код", "Дата выхода"])
        self.episodes_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #E0E0E0;
                font-size: 12px;
            }
            QHeaderView::section {
                background-color: #4CAF50;
                color: white;
                font-weight: bold;
                padding: 6px;
            }
            QTableWidget::item {
                padding: 4px;
            }
            QTableWidget::item:selected {
                background-color: #C8E6C9;
            }
        """)

        # Настройка таблицы
        self.episodes_table.horizontalHeader().setStretchLastSection(True)
        self.episodes_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.episodes_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.episodes_table.doubleClicked.connect(self.show_episode_details)

        layout.addWidget(self.episodes_table)

        # Область для деталей эпизода
        self.episode_details_label = QLabel("Дважды щелкните на эпизоде для просмотра деталей")
        self.episode_details_label.setWordWrap(True)
        self.episode_details_label.setStyleSheet("""
            margin: 10px; 
            padding: 12px; 
            border: 1px solid #81C784;
            border-radius: 6px;
            background-color: #5CAD4A;
        """)
        layout.addWidget(self.episode_details_label)

        self.tab_widget.addTab(widget, "Список эпизодов")

        # Переменная для хранения всех эпизодов
        self.all_episodes = []

    def load_all_episodes(self):
        """Загрузка всех эпизодов"""
        try:
            from api import get_all_episodes

            self.episodes_status_label.setText("🔄 Загрузка эпизодов...")

            # Получаем все эпизоды
            self.all_episodes = get_all_episodes()

            if self.all_episodes:
                self.display_episodes_table(self.all_episodes)
                self.episodes_status_label.setText(f"✅ Загружено {len(self.all_episodes)} эпизодов")

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Список эпизодов", f"Загружено {len(self.all_episodes)} эпизодов")
            else:
                self.episodes_status_label.setText("❌ Не удалось загрузить эпизоды")

        except Exception as e:
            self.episodes_status_label.setText(f"❌ Ошибка загрузки: {e}")
            print(f"Load episodes error: {e}")

    def display_episodes_table(self, episodes):
        """Отображение эпизодов в таблице"""
        self.episodes_table.setRowCount(len(episodes))

        for row, episode in enumerate(episodes):
            # ID эпизода
            id_item = QTableWidgetItem(str(episode.get('id', '')))
            self.episodes_table.setItem(row, 0, id_item)

            # Название эпизода
            name_item = QTableWidgetItem(episode.get('name', 'N/A'))
            self.episodes_table.setItem(row, 1, name_item)

            # Код эпизода
            episode_item = QTableWidgetItem(episode.get('episode', 'N/A'))
            self.episodes_table.setItem(row, 2, episode_item)

            # Дата выхода
            date_item = QTableWidgetItem(episode.get('air_date', 'N/A'))
            self.episodes_table.setItem(row, 3, date_item)

        # Автоматическое изменение размера колонок
        self.episodes_table.resizeColumnsToContents()

    def filter_episodes(self, season_filter):
        """Фильтрация эпизодов по сезону"""
        if not self.all_episodes:
            return

        if season_filter == "Все сезоны":
            filtered_episodes = self.all_episodes
        else:
            # Извлекаем номер сезона (например, "Сезон 1" -> 1)
            season_num = int(season_filter.split()[-1])
            season_prefix = f"S{season_num:02d}"
            filtered_episodes = [ep for ep in self.all_episodes if ep.get('episode', '').startswith(season_prefix)]

        self.display_episodes_table(filtered_episodes)
        self.episodes_status_label.setText(f"📊 Показано {len(filtered_episodes)} эпизодов")

    def show_episode_details(self, item):
        """Показать детали выбранного эпизода"""
        row = item.row()

        try:
            episode = self.all_episodes[row]

            episode_name = episode.get('name', 'N/A')
            episode_code = episode.get('episode', 'N/A')
            air_date = episode.get('air_date', 'N/A')
            characters_count = len(episode.get('characters', []))

            # Форматируем детали
            details_text = f"""
            <h3>🎬 {episode_name}</h3>
            <b>Код эпизода:</b> {episode_code}<br>
            <b>Дата выхода:</b> {air_date}<br>
            <b>Персонажей:</b> {characters_count}<br>
            <b>ID эпизода:</b> {episode.get('id', 'N/A')}
            """

            self.episode_details_label.setText(details_text)

        except Exception as e:
            self.episode_details_label.setText(f"❌ Ошибка загрузки деталей: {e}")

    def create_encyclopedia_tab(self):
        """Вкладка энциклопедии"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Заголовок
        title_label = QLabel("📚 Энциклопедия персонажей")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        # Статистика
        self.encyclopedia_stats_label = QLabel("Загрузите энциклопедию")
        self.encyclopedia_stats_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(self.encyclopedia_stats_label)

        # Кнопки управления
        buttons_layout = QHBoxLayout()

        load_button = QPushButton("🔄 Загрузить энциклопедию")
        load_button.clicked.connect(self.load_encyclopedia)

        clear_button = QPushButton("🗑️ Очистить энциклопедию")
        clear_button.clicked.connect(self.clear_encyclopedia)

        buttons_layout.addWidget(load_button)
        buttons_layout.addWidget(clear_button)
        layout.addLayout(buttons_layout)

        # Список персонажей
        self.encyclopedia_list = QListWidget()
        self.encyclopedia_list.itemClicked.connect(self.show_encyclopedia_character_details)
        layout.addWidget(self.encyclopedia_list)

        # Область для деталей персонажа
        self.encyclopedia_details_label = QLabel("Выберите персонажа из списка для просмотра деталей")
        self.encyclopedia_details_label.setWordWrap(True)
        self.encyclopedia_details_label.setStyleSheet(
            "margin: 10px; padding: 10px; border: 1px solid #ccc; background-color: #690a03;")
        layout.addWidget(self.encyclopedia_details_label)

        # Кнопка удаления выбранного персонажа
        self.delete_character_btn = QPushButton("❌ Удалить выбранного персонажа")
        self.delete_character_btn.clicked.connect(self.delete_character_from_encyclopedia)
        self.delete_character_btn.setEnabled(False)
        layout.addWidget(self.delete_character_btn)

        layout.addStretch()
        self.tab_widget.addTab(widget, "Энциклопедия")

    def load_encyclopedia(self):
        """Загрузка и отображение энциклопедии"""
        try:
            from storage import load_encyclopedia

            encyclopedia = load_encyclopedia()

            # Очищаем список
            self.encyclopedia_list.clear()

            if encyclopedia:
                # Добавляем персонажей в список
                for character_name in sorted(encyclopedia.keys()):
                    self.encyclopedia_list.addItem(character_name)

                # Обновляем статистику
                character_count = len(encyclopedia)
                self.encyclopedia_stats_label.setText(f"📊 Всего персонажей: {character_count}")

                # Добавляем в историю
                from storage import add_to_history
                add_to_history("Энциклопедия", f"Загружено {character_count} персонажей")

            else:
                self.encyclopedia_stats_label.setText("📚 Энциклопедия пуста")
                self.encyclopedia_details_label.setText(
                    "Энциклопедия пуста. Добавьте персонажей через поиск или случайный выбор.")

        except Exception as e:
            self.encyclopedia_stats_label.setText("❌ Ошибка загрузки энциклопедии")
            print(f"Load encyclopedia error: {e}")

    def show_encyclopedia_character_details(self, item):
        """Показать детали выбранного персонажа"""
        character_name = item.text()

        try:
            from storage import load_encyclopedia

            encyclopedia = load_encyclopedia()

            if character_name in encyclopedia:
                character = encyclopedia[character_name]

                # Простой текст без HTML
                details_text = f"""🎭 {character['name']}

    Статус: {character['status']}
    Вид: {character['species']}
    Локация: {character['location']}
    Эпизодов: {character['episode_count']}"""

                self.encyclopedia_details_label.setText(details_text)
                self.delete_character_btn.setEnabled(True)

        except Exception as e:
            self.encyclopedia_details_label.setText(f"❌ Ошибка загрузки деталей персонажа: {e}")

    def delete_character_from_encyclopedia(self):
        """Удаление выбранного персонажа из энциклопедии"""
        current_item = self.encyclopedia_list.currentItem()

        if not current_item:
            return

        character_name = current_item.text()

        try:
            from storage import load_encyclopedia, save_encyclopedia, add_to_history

            # Подтверждение удаления
            reply = QMessageBox.question(
                self,
                "Подтверждение удаления",
                f"Вы уверены, что хотите удалить персонажа '{character_name}' из энциклопедии?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                encyclopedia = load_encyclopedia()

                if character_name in encyclopedia:
                    # Удаляем персонажа
                    del encyclopedia[character_name]

                    # Сохраняем обновленную энциклопедию
                    if save_encyclopedia(encyclopedia):
                        QMessageBox.information(
                            self,
                            "Успех",
                            f"Персонаж '{character_name}' удален из энциклопедии!"
                        )

                        # Обновляем интерфейс
                        self.load_encyclopedia()
                        self.encyclopedia_details_label.setText("Выберите персонажа из списка для просмотра деталей")
                        self.delete_character_btn.setEnabled(False)

                        # Добавляем в историю
                        add_to_history("Удаление из энциклопедии", character_name)
                    else:
                        QMessageBox.warning(
                            self,
                            "Ошибка",
                            "Не удалось сохранить изменения"
                        )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при удалении персонажа: {e}")

    def clear_encyclopedia(self):
        """Полная очистка энциклопедии"""
        try:
            from storage import save_encyclopedia, add_to_history

            # Подтверждение очистки
            reply = QMessageBox.question(
                self,
                "Подтверждение очистки",
                "Вы уверены, что хотите полностью очистить энциклопедию? Это действие нельзя отменить.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Сохраняем пустую энциклопедию
                if save_encyclopedia({}):
                    QMessageBox.information(
                        self,
                        "Успех",
                        "Энциклопедия полностью очищена!"
                    )

                    # Обновляем интерфейс
                    self.load_encyclopedia()
                    self.encyclopedia_details_label.setText(
                        "Энциклопедия пуста. Добавьте персонажей через поиск или случайный выбор.")
                    self.delete_character_btn.setEnabled(False)

                    # Добавляем в историю
                    add_to_history("Очистка энциклопедии", "Все персонажи удалены")
                else:
                    QMessageBox.warning(
                        self,
                        "Ошибка",
                        "Не удалось очистить энциклопедию"
                    )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при очистке энциклопедии: {e}")

    def create_history_tab(self):
        """Вкладка истории действий"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Заголовок
        title_label = QLabel("📋 История действий")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)

        # Кнопки управления
        buttons_layout = QHBoxLayout()

        load_history_btn = QPushButton("🔄 Загрузить историю")
        load_history_btn.clicked.connect(self.load_history)

        clear_history_btn = QPushButton("🗑️ Очистить историю")
        clear_history_btn.clicked.connect(self.clear_history)

        export_json_btn = QPushButton("📤 Экспорт в JSON")
        export_json_btn.clicked.connect(self.export_history_to_json)

        buttons_layout.addWidget(load_history_btn)
        buttons_layout.addWidget(clear_history_btn)
        buttons_layout.addWidget(export_json_btn)
        layout.addLayout(buttons_layout)

        # Область для отображения истории
        self.history_text = QTextEdit()
        self.history_text.setPlaceholderText("Нажмите 'Загрузить историю' для просмотра действий...")
        self.history_text.setReadOnly(True)
        layout.addWidget(self.history_text)

        # Статистика
        self.history_stats_label = QLabel("История не загружена")
        self.history_stats_label.setStyleSheet("font-size: 12px; color: #666;")
        layout.addWidget(self.history_stats_label)

        layout.addStretch()
        self.tab_widget.addTab(widget, "История")

    def load_history(self):
        """Загрузка и отображение истории действий"""
        try:
            from pathlib import Path

            history_file = Path("history.txt")

            if history_file.exists():
                with open("history.txt", "r", encoding="utf-8") as file:
                    history_content = file.read()

                if history_content:
                    self.history_text.setText(history_content)

                    # Подсчет количества записей
                    lines = [line for line in history_content.split('\n') if line.strip()]
                    record_count = len(lines)
                    self.history_stats_label.setText(f"📊 Всего записей: {record_count}")

                    # Добавляем в историю (мета-история 😄)
                    from storage import add_to_history
                    add_to_history("Просмотр истории", f"Загружено {record_count} записей")
                else:
                    self.history_text.setText("История действий пуста")
                    self.history_stats_label.setText("📋 История пуста")
            else:
                self.history_text.setText("Файл истории не найден")
                self.history_stats_label.setText("❌ Файл истории не существует")

        except Exception as e:
            self.history_text.setText(f"❌ Ошибка загрузки истории: {e}")
            self.history_stats_label.setText("❌ Ошибка загрузки")

    def clear_history(self):
        """Очистка истории действий"""
        try:
            from storage import add_to_history

            # Подтверждение очистки
            reply = QMessageBox.question(
                self,
                "Подтверждение очистки",
                "Вы уверены, что хотите полностью очистить историю действий? Это действие нельзя отменить.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                with open("history.txt", "w", encoding="utf-8") as file:
                    file.write("")

                # Обновляем интерфейс
                self.history_text.setText("История действий очищена")
                self.history_stats_label.setText("📋 История очищена")

                # Добавляем запись об очистке
                add_to_history("Очистка истории", "Вся история удалена")

                QMessageBox.information(
                    self,
                    "Успех",
                    "История действий полностью очищена!"
                )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при очистке истории: {e}")

    def export_history_to_json(self):
        """Экспорт истории в JSON файл"""
        try:
            from pathlib import Path
            import json
            from datetime import datetime

            history_file = Path("history.txt")

            if not history_file.exists():
                QMessageBox.warning(self, "Ошибка", "Файл истории не найден")
                return

            with open("history.txt", "r", encoding="utf-8") as file:
                history_content = file.read()

            if not history_content.strip():
                QMessageBox.warning(self, "Ошибка", "История действий пуста")
                return

            # Парсим историю в структурированный формат
            lines = [line for line in history_content.split('\n') if line.strip()]
            history_data = {
                "export_timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_actions": len(lines),
                "actions": []
            }

            for line in lines:
                # Парсим строку истории (формат: "timestamp - action: details")
                parts = line.split(' - ', 1)
                if len(parts) == 2:
                    timestamp, action_details = parts
                    action_parts = action_details.split(': ', 1)

                    action_data = {
                        "timestamp": timestamp.strip(),
                        "action": action_parts[0].strip() if action_parts else "Unknown",
                        "details": action_parts[1].strip() if len(action_parts) > 1 else ""
                    }
                    history_data["actions"].append(action_data)

            # Сохраняем в JSON
            json_filename = f"history_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(json_filename, "w", encoding="utf-8") as json_file:
                json.dump(history_data, json_file, ensure_ascii=False, indent=2)

            # Добавляем в историю
            from storage import add_to_history
            add_to_history("Экспорт истории", f"Экспортировано в {json_filename}")

            QMessageBox.information(
                self,
                "Успех",
                f"История экспортирована в файл:\n{json_filename}"
            )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Ошибка при экспорте истории: {e}")

    def show_character_search(self):
        self.tab_widget.setCurrentIndex(1)

    def show_episode_search(self):
        self.tab_widget.setCurrentIndex(2)

    def show_location_search(self):
        self.tab_widget.setCurrentIndex(3)

    def show_random_character(self):
        self.tab_widget.setCurrentIndex(4)

    def show_episodes_list(self):
        self.tab_widget.setCurrentIndex(5)

    def show_encyclopedia(self):
        self.tab_widget.setCurrentIndex(6)

    def show_history(self):
        self.tab_widget.setCurrentIndex(7)
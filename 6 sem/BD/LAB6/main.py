import sys
import json
import pandas as pd
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import subprocess
import os

# Обновленная цветовая схема с оранжевыми акцентами
STYLE_SHEET = """
/* Основной фон окна */
QMainWindow {
    background: #4d4d4d;
}
/* Стиль кнопок */
QPushButton {
    background-color: #FFA500; /* Оранжевый */
    color: white;
    padding: 10px;
    border: none;
    border-radius: 4px;
    font-size: 12pt;
}
QPushButton:hover {
    background-color: #FF8C00; /* Темно-оранжевый */
}
QPushButton:pressed {
    background-color: #D2691E; /* Коричнево-оранжевый */
}
/* Таблицы */
QTableWidget {
    background-color: #6e6e6e;
    alternate-background-color: #3a3a3a;
    gridline-color: #FFA500;
    color: white;
    font-size: 10pt;
    border: none;
    selection-background-color: #FF8C00;
    selection-color: white;
}
QHeaderView::section {
    background-color: #FFA500;
    color: white;
    padding: 8px;
    border: 1px solid #FF8C00;
    font-weight: bold;
}
/* Поля ввода */
QLineEdit {
    padding: 8px;
    border: 1px solid #3a3a3a;
    border-radius: 4px;
    background-color: #6e6e6e;
    color: white;
}
/* Списки */
QListWidget {
    background-color: #6e6e6e;
    border-radius: 6px;
    padding: 8px;
    color: white;
}
/* Диалоги */
QDialog {
    background-color: #4d4d4d; /* Цвет фона диалогового окна */
    color: white; /* Цвет текста */
    border: 2px solid #FFA500; /* Оранжевая рамка */
    border-radius: 10px; /* Скругление углов */
}
QDialog QLabel {
    color: black; /* Цвет текста меток */
}
QDialog QPushButton {
    background-color: #FFA500; /* Оранжевые кнопки */
    color: black;
    padding: 8px 16px;
    border: none;
    border-radius: 4px;
    font-size: 12pt;
}
QDialog QPushButton:hover {
    background-color: #FF8C00; /* Темно-оранжевый при наведении */
}
QDialog QPushButton:pressed {
    background-color: #D2691E; /* Коричнево-оранжевый при нажатии */
}
/* Заголовки */
QLabel {
    color: white;
    
/* Кнопка сохранения */
QAction#save_changes {
    background-color: #27ae60; /* Зеленый */
    color: white;
    padding: 8px 16px;
    border: none;
    border-radius: 4px;
    font-size: 12pt;
}
QAction#save_changes:hover {
    background-color: #2ecc71; /* Светло-зеленый */
}
QAction#save_changes:pressed {
    background-color: #16a085; /* Бирюзовый */
    
QPushButton#add_row_btn {
    background-color: #27ae60; /* Зеленый */
    color: white;
    padding: 8px 16px;
    border: none;
    border-radius: 4px;
    font-size: 12pt;
}
QPushButton#add_row_btn:hover {
    background-color: #2ecc71; /* Светло-зеленый */
}
QPushButton#add_row_btn:pressed {
    background-color: #16a085; /* Бирюзовый */
}

QPushButton#delete_row_btn {
    background-color: #c0392b; /* Красный */
    color: white;
    padding: 8px 16px;
    border: none;
    border-radius: 4px;
    font-size: 12pt;
}
QPushButton#delete_row_btn:hover {
    background-color: #e74c3c; /* Светло-красный */
}
QPushButton#delete_row_btn:pressed {
    background-color: #b03a2e; /* Темно-красный */
}
"""

def connect_db():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="kindergarden",
            user="postgres",
            password="7503"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        return conn
    except Exception as e:
        QMessageBox.critical(None, "Ошибка подключения", f"<b>Не удалось подключиться к БД:</b><br>{str(e)}")
        return None

class FieldWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        # QLineEdit для основной части (имя_поля:тип_данных)
        self.colEdit = QLineEdit()
        self.colEdit.setPlaceholderText("Table_name:data_type")
        # QCheckBox для указания FK
        self.fkCheck = QCheckBox("FK")
        # QLineEdit для данных внешнего ключа (например, таблица(поле))
        self.fkEdit = QLineEdit()
        self.fkEdit.setPlaceholderText("table(field)")
        self.fkEdit.setEnabled(False)
        # При переключении чекбокса включаем/отключаем QLineEdit
        self.fkCheck.toggled.connect(self.fkEdit.setEnabled)
        layout.addWidget(self.colEdit)
        layout.addWidget(self.fkCheck)
        layout.addWidget(self.fkEdit)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SQLManager")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet(STYLE_SHEET)
        self.current_table = None

        # Главный виджет и раскладка
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # Правая панель (контент)
        self.content_area = QStackedWidget()

        # Левая панель (меню таблиц)
        left_frame = QFrame()
        left_frame.setFixedWidth(250)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(10, 10, 10, 10)
        left_layout.setSpacing(10)
        title_label = QLabel("<b>Tables</b>")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(title_label)
        self.table_list = QListWidget()
        self.load_tables()
        left_layout.addWidget(self.table_list)

        # Добавляем виджеты в обратном порядке: сначала контент, потом список таблиц
        main_layout.addWidget(self.content_area)
        main_layout.addWidget(left_frame)

        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

        # Панель инструментов вверху
        toolbar = QToolBar()
        toolbar.setIconSize(QSize(24, 24))
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, toolbar)

        # Кнопки инструментов
        self.create_table_btn = QPushButton(QIcon("icons\\add.png"), "Create table")
        self.delete_table_btn = QPushButton(QIcon("icons\\delete.png"), "Delete table")
        self.commands_btn = QPushButton(QIcon("icons\\script.png"), "Commands")
        self.backup_btn = QPushButton(QIcon("icons\\backup.png"), "Backup")

        # Кнопка экспорта таблицы
        self.export_btn = QPushButton(QIcon("icons\\export.png"), "Export table")

        # Растягиваем кнопки на всю строку
        toolbar_layout = QHBoxLayout()
        toolbar_layout.setContentsMargins(0, 0, 0, 0)
        toolbar_layout.setSpacing(5)
        toolbar_layout.addWidget(self.create_table_btn, 1)
        toolbar_layout.addWidget(self.delete_table_btn, 1)
        toolbar_layout.addWidget(self.commands_btn, 1)
        toolbar_layout.addWidget(self.backup_btn, 1)
        toolbar_layout.addWidget(self.export_btn, 1)  # Добавляем кнопку экспорта

        toolbar_widget = QWidget()
        toolbar_widget.setLayout(toolbar_layout)
        toolbar.addWidget(toolbar_widget)

        # Статусная строка
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Done")

        # Привязка событий
        self.table_list.itemClicked.connect(self.show_table_content)
        self.create_table_btn.clicked.connect(self.open_create_table_dialog)
        self.delete_table_btn.clicked.connect(self.delete_table)
        self.commands_btn.clicked.connect(self.open_commands_dialog)
        self.backup_btn.clicked.connect(self.open_backup_dialog)
        self.export_btn.clicked.connect(self.export_current_table)

    # В классе MainWindow
    def open_backup_dialog(self):
        dialog = BackupDialog(parent=self)
        dialog.exec()

    def reload_data(self):
        self.load_tables()           # Обновляем список таблиц
        self.show_table_content(QListWidgetItem(self.current_table))
        self.status_bar.showMessage("Data updated", 3000)

    def show_welcome_screen(self):
        welcome = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setLayout(layout)
        self.content_area.addWidget(welcome)
        self.content_area.setCurrentWidget(welcome)

    def load_tables(self):
        self.table_list.clear()
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='kindergarden'")
                tables = [row[0] for row in cursor.fetchall()]
                self.table_list.addItems(tables)
                print(f"Loaded tables: {tables}")  # Отладочный вывод
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Couldn't find tables: {str(e)}")
            finally:
                conn.close()

    def show_table_content(self, item):
        self.current_table = item.text()
        self.status_bar.showMessage(f"Loaded table: {self.current_table}")

        # Создаем виджет контента
        content = QWidget()
        layout = QVBoxLayout()

        # Создаем таблицу
        table_widget = QTableWidget()
        conn = connect_db()

        if conn:
            try:
                df = pd.read_sql(f'SELECT * FROM kindergarden."{self.current_table}"', conn)
                print(f"Table data {self.current_table}: {df}")  # Отладочный вывод

                table_widget.setColumnCount(df.shape[1])
                table_widget.setHorizontalHeaderLabels(df.columns)
                table_widget.setRowCount(df.shape[0])

                for i, row in df.iterrows():
                    for j, value in enumerate(row):
                        cell_item = QTableWidgetItem(str(value))
                        cell_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        table_widget.setItem(i, j, cell_item)

                table_widget.resizeColumnsToContents()

                # Включаем редактирование ячеек
                table_widget.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked)

                # Добавляем контекстное меню
                table_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
                table_widget.customContextMenuRequested.connect(
                    lambda pos: self.show_table_context_menu(table_widget, pos))

            except Exception as e:
                QMessageBox.critical(self, "Error", f"Couldn't load data: {str(e)}")
            finally:
                conn.close()

        # Контейнер для кнопок
        button_layout = QHBoxLayout()

        # Кнопка добавления строки
        add_row_btn = QPushButton(QIcon("icons\\add.png"), "Add Row")
        add_row_btn.clicked.connect(lambda: self.add_row(self.current_table))
        button_layout.addWidget(add_row_btn)

        # Кнопка удаления строки
        delete_row_btn = QPushButton(QIcon("icons\\delete.png"), "Delete Row")
        delete_row_btn.clicked.connect(lambda: self.delete_selected_row(table_widget))
        button_layout.addWidget(delete_row_btn)

        # Добавляем таблицу и кнопки в основной лейаут
        layout.addWidget(table_widget)
        layout.addLayout(button_layout)

        content.setLayout(layout)
        self.content_area.addWidget(content)
        self.content_area.setCurrentWidget(content)

    def add_row(self, table_name):
        dialog = EditRowDialog(self, table_name)
        dialog.setWindowTitle("Add Row")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.show_table_content(QListWidgetItem(self.current_table))

    def delete_selected_row(self, table):
        selected_row = table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Warning", "Select a line to delete!")
            return

        id_value = table.item(selected_row, 0).text()  # Предполагается, что первый столбец - это ID
        confirm = QMessageBox.question(
            self,
            "Confirm",
            f"Delete record ID={id_value}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            conn = connect_db()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute(f'DELETE FROM kindergarden."{self.current_table}" WHERE id = %s', (id_value,))
                    conn.commit()
                    QMessageBox.information(self, "Success", "Record deleted!")
                    self.show_table_content(QListWidgetItem(self.current_table))
                except Exception as e:
                    QMessageBox.critical(self, "Error", str(e))
                finally:
                    conn.close()

    def show_table_context_menu(self, table, pos):
        menu = QMenu(self)
        save_changes_action = QAction(QIcon("icons\\save.png"), "Save changes", self)
        menu.addAction(save_changes_action)

        action = menu.exec(table.mapToGlobal(pos))
        if action and action.text() == "Save changes":
            self.save_table_changes(table)

    def save_table_changes(self, table):
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                rows = table.rowCount()
                cols = table.columnCount()
                headers = [table.horizontalHeaderItem(i).text() for i in range(cols)]

                for row in range(rows):
                    id_value = table.item(row, 0).text()  # Предполагается, что первый столбец - это ID
                    updates = []
                    params = []

                    for col in range(1, cols):  # Пропускаем первый столбец (ID)
                        new_value = table.item(row, col).text()
                        updates.append(f"{headers[col]} = %s")
                        params.append(new_value)

                    params.append(id_value)  # Добавляем ID в конец параметров

                    query = f'UPDATE kindergarden."{self.current_table}" SET {", ".join(updates)} WHERE id = %s'
                    cursor.execute(query, params)

                conn.commit()
                QMessageBox.information(self, "Success", "Changes saved!")

            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
            finally:
                conn.close()

    def delete_row(self, table):
        selected_row = table.currentRow()
        if selected_row >= 0:
            id_value = table.item(selected_row, 0).text()
            confirm = QMessageBox.question(
                self,
                "Подтверждение",
                f"Delete record ID={id_value}?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if confirm == QMessageBox.StandardButton.Yes:
                conn = connect_db()
                if conn:
                    try:
                        cursor = conn.cursor()
                        cursor.execute(f"DELETE FROM {self.current_table} WHERE id = %s", (id_value,))
                        QMessageBox.information(self, "Success!", "Record deleted!")
                        self.show_table_content(QListWidgetItem(self.current_table))
                    except Exception as e:
                        QMessageBox.critical(self, "Error", str(e))
                    finally:
                        conn.close()

    def delete_table(self):
        if not self.current_table:
            QMessageBox.warning(self, "Warning", "Select a table to delete!")
            return
        confirm = QMessageBox.question(
            self,
            "Confirm",
            f"Delete table? '{self.current_table}'? You cannot undo this action!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            conn = connect_db()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute(f'DROP TABLE IF EXISTS kindergarden."{self.current_table}" CASCADE')
                    QMessageBox.information(self, "Success", f"Table '{self.current_table}' deleted!")
                    self.load_tables()
                    self.show_welcome_screen()
                except Exception as e:
                    QMessageBox.critical(self, "Error", str(e))
                finally:
                    conn.close()

    def edit_row(self, table):
        selected_row = table.currentRow()
        if selected_row >= 0:
            id_value = table.item(selected_row, 0).text()
            dialog = EditRowDialog(self, self.current_table, id_value)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                self.show_table_content(QListWidgetItem(self.current_table))

    def export_current_table(self):
        if not self.current_table:
            QMessageBox.warning(self, "Warning", "Select a table to export!")
            return
        self.export_table(self.current_table)

    def add_row(self, table_name):
        dialog = EditRowDialog(self, table_name)
        dialog.setWindowTitle("Add line")
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.show_table_content(QListWidgetItem(table_name))

    def open_create_table_dialog(self):
        dialog = CreateTableDialog()
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_tables()

    def open_commands_dialog(self):
        dialog = CommandsDialog()
        dialog.exec()

    def open_backup_dialog(self):
        dialog = BackupDialog()
        dialog.exec()

class CreateTableDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Creaate table")
        self.setWindowIcon(QIcon("icons\\add_table.png"))
        self.setStyleSheet(STYLE_SHEET)  # Применяем общий стиль
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        self.table_name = QLineEdit()
        self.table_name.setPlaceholderText("Name")
        self.table_name.setStyleSheet("padding: 8px; font-size: 14px;")
        layout.addWidget(self.table_name)
        # Вместо обычного QVBoxLayout для полей создаём отдельный контейнер для FieldWidget-ов
        self.fields_layout = QVBoxLayout()
        self.add_field()  # Добавляем начальное поле
        layout.addLayout(self.fields_layout)
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton(QIcon("icons\\add_field.png"), "Add line")
        self.add_btn.setStyleSheet("background-color: #FFA500; color: white; padding: 8px; border-radius: 4px;")
        self.create_btn = QPushButton(QIcon("icons\\check.png"), "Create table")
        self.create_btn.setStyleSheet("background-color: #FFA500; color: white; padding: 8px; border-radius: 4px;")
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.create_btn)
        layout.addLayout(btn_layout)
        self.add_btn.clicked.connect(self.add_field)
        self.create_btn.clicked.connect(self.create_table)
        self.setLayout(layout)

    def add_field(self):
        field_widget = FieldWidget()
        self.fields_layout.addWidget(field_widget)

    def create_table(self):
        table_name = self.table_name.text().strip()
        if not table_name:
            QMessageBox.warning(self, "Error", "Enter name!")
            return

        columns = []
        # Перебираем все добавленные поля (FieldWidget)
        for i in range(self.fields_layout.count()):
            widget = self.fields_layout.itemAt(i).widget()
            if widget:
                main_text = widget.colEdit.text().strip()
                if not main_text:
                    continue  # Пропускаем пустые поля
                # Если галочка FK установлена, добавляем информацию о внешнем ключе
                if widget.fkCheck.isChecked():
                    fk_text = widget.fkEdit.text().strip()
                    if not fk_text:
                        QMessageBox.warning(self, "Ошибка", f"Заполните поле внешнего ключа для '{main_text}'")
                        return
                    column_def = f"{main_text} REFERENCES {fk_text}"
                else:
                    # Если нет FK, ожидаем формат "column:TYPE"
                    if ":" in main_text:
                        col_name, data_type = main_text.split(":", 1)
                        column_def = f"{col_name.strip()} {data_type.strip()}"
                    else:
                        QMessageBox.warning(self, "Ошибка", f"Некорректный формат поля: {main_text}")
                        return
                columns.append(column_def)

        query = f'CREATE TABLE kindergarden."{table_name}" (id SERIAL PRIMARY KEY, {", ".join(columns)});'
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(query)
                QMessageBox.information(self, "Успех", "Таблица создана!")
                self.accept()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", str(e))
            finally:
                conn.close()


# Новый диалог для отображения результатов запроса
class QueryResultDialog(QDialog):
    def __init__(self, df, query_name, parent=None):
        super().__init__(parent)
        self.df = df
        self.setWindowTitle(f"Результат запроса: {query_name}")
        self.resize(800, 600)
        layout = QVBoxLayout(self)

        # Таблица с результатами
        self.table_widget = QTableWidget()
        self.table_widget.setRowCount(df.shape[0])
        self.table_widget.setColumnCount(df.shape[1])
        self.table_widget.setHorizontalHeaderLabels(df.columns)
        self.table_widget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for i, row in df.iterrows():
            for j, value in enumerate(row):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table_widget.setItem(i, j, item)
        layout.addWidget(self.table_widget)

        # Кнопка сохранения результата
        self.save_btn = QPushButton("Save result")
        layout.addWidget(self.save_btn)
        self.save_btn.clicked.connect(self.save_result)

    def save_result(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save result", "", "Excel Files (*.xlsx)")
        if file_path:
            try:
                self.df.to_excel(file_path, index=False)
                QMessageBox.information(self, "Success", f"Result saved in {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))


class CommandsDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Запросы")
        self.setWindowIcon(QIcon("icons\\script.png"))
        self.setStyleSheet("""
            QDialog {
                background-color: #6e6e6e; /* Цвет фона */
                color: black; /* Цвет текста */
                border: none; /* Убираем окантовку */
                border-radius: 10px; /* Оставляем скругление углов */
            }
        """)
        self.setMinimumSize(800, 600)
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(20, 20, 20, 20)
        self.layout.setSpacing(15)

        # Список запросов с категориями
        self.query_list = QListWidget()
        self.query_list.setStyleSheet("""
            QListWidget {
                border: none; /* Убираем окантовку списка */
                padding: 10px;
            }
            QListWidget::item {
                padding: 8px;
            }
            QListWidget::item:selected {
                background: #FFA500; /* Оранжевый цвет при выделении */
                color: black;
            }
        """)

        # Кнопки управления
        btn_layout = QHBoxLayout()
        execute_btn = QPushButton(QIcon("icons\\run.png"), "Выполнить")
        add_btn = QPushButton(QIcon("icons\\add_query.png"), "Добавить")
        delete_btn = QPushButton(QIcon("icons\\delete_query.png"), "Удалить")
        for btn in [execute_btn, add_btn, delete_btn]:
            btn.setStyleSheet("""
                QPushButton {
                    background: #FFA500; /* Оранжевый */
                    color: black;
                    padding: 12px 24px;
                    border-radius: 6px;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: #FF8C00; /* Темно-оранжевый */
                }
            """)
            btn.setIconSize(QSize(32, 32))
            btn_layout.addWidget(btn)

        # Загрузка запросов
        self.load_queries()

        # Сборка интерфейса
        self.layout.addWidget(QLabel("<h3>Сохраненные запросы</h3>"))
        self.layout.addWidget(self.query_list)
        self.layout.addLayout(btn_layout)
        self.setLayout(self.layout)

        # Привязка событий
        execute_btn.clicked.connect(self.execute_query)
        add_btn.clicked.connect(self.add_query)
        delete_btn.clicked.connect(self.delete_query)

    def load_queries(self):
        """Загрузка запросов из JSON с правильной структурой"""
        self.query_list.clear()
        try:
            # Проверяем существование файла
            if not os.path.exists("queries.json"):
                with open("queries.json", "w", encoding='utf-8') as f:
                    json.dump({}, f)  # Создаем пустой JSON файл

            # Загружаем данные из файла
            with open("queries.json", "r", encoding='utf-8') as f:
                try:
                    self.queries = json.load(f)
                except json.JSONDecodeError:
                    self.queries = {}  # Если файл пуст или содержит некорректный JSON

            # Проверяем, что self.queries — словарь
            if not isinstance(self.queries, dict):
                self.queries = {}

            # Отображаем запросы
            for category in self.queries:
                # Добавляем заголовок категории
                header = QListWidgetItem(f"Category: {category}")
                header.setFont(QFont("Arial", 12, QFont.Weight.Bold))
                header.setForeground(QColor("#e74c3c"))
                header.setData(Qt.ItemDataRole.UserRole, "category")  # Метка категории
                self.query_list.addItem(header)
                # Добавляем запросы
                for name in self.queries[category]:
                    item = QListWidgetItem(f"  • {name}")
                    item.setForeground(QColor("black"))
                    item.setData(Qt.ItemDataRole.UserRole, category)  # Сохраняем категорию в данных элемента
                    self.query_list.addItem(item)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load commands: {str(e)}")

    def execute_query(self):
        current_item = self.query_list.currentItem()
        if not current_item:
            return

        # Если выбран заголовок категории, сообщаем об ошибке
        category = current_item.data(Qt.ItemDataRole.UserRole)
        if category == "category":
            QMessageBox.warning(self, "Error", "Select a command, not a category!")
            return

        query_name = current_item.text().replace("  • ", "").strip()
        if category not in self.queries or query_name not in self.queries[category]:
            QMessageBox.warning(self, "Error", "Couldnt find command!")
            return

        query = self.queries[category][query_name]
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(query)
                result = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                df = pd.DataFrame(result, columns=columns)
                # Открываем диалог, показывающий результаты с кнопкой "Сохранить результат"
                result_dialog = QueryResultDialog(df, query_name, self)
                result_dialog.exec()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
            finally:
                conn.close()

    def add_query(self):
        # Диалог добавления запроса
        name, ok = QInputDialog.getText(self, "New command", "Name:")
        if not (ok and name):
            return
        query, ok = QInputDialog.getMultiLineText(self, "SQL", "Command:")
        if not (ok and query):
            return
        category, ok = QInputDialog.getItem(
            self, "Category", "Select a category:",
            ["Kid", "Employee", "job", "Class", "Medicard", "Inventory", "group"],
            editable=False
        )
        if not ok:
            return

        # Сохранение в JSON
        try:
            # Проверяем существование файла
            if not os.path.exists("queries.json"):
                with open("queries.json", "w", encoding='utf-8') as f:
                    json.dump({}, f)  # Создаем пустой JSON файл

            # Загружаем данные из файла
            with open("queries.json", "r+", encoding='utf-8') as f:
                try:
                    data = json.load(f)
                except json.JSONDecodeError:
                    data = {}  # Если файл пуст или содержит некорректный JSON

                # Проверяем, что data — словарь
                if not isinstance(data, dict):
                    data = {}

                # Добавляем новую команду
                if category not in data:
                    data[category] = {}
                data[category][name] = query

                # Сохраняем обновленные данные
                f.seek(0)
                json.dump(data, f, indent=4, ensure_ascii=False)
                f.truncate()  # Очищаем остаток файла, если новый JSON короче старого
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save command: {str(e)}")
            return

        # Обновляем список
        self.load_queries()

    def delete_query(self):
        current_item = self.query_list.currentItem()
        if not current_item or current_item.font().bold():
            return

        # Ищем категорию вверх по списку
        category = None
        for row in reversed(range(self.query_list.currentRow())):
            item = self.query_list.item(row)
            if item.font().bold():
                category = item.text().split(': ')[1]
                break

        if not category:
            QMessageBox.warning(self, "Error", "Couldn select a category!")
            return

        name = current_item.text().split('• ')[1]
        confirm = QMessageBox.question(
            self,
            "Confirm",
            f"Delete command '{name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                with open("queries.json", "r+", encoding='utf-8') as f:
                    data = json.load(f)
                    del data[category][name]
                    if not data[category]:
                        del data[category]
                    f.seek(0)
                    json.dump(data, f, indent=4, ensure_ascii=False)
                    f.truncate()
                self.query_list.takeItem(self.query_list.currentRow())
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))


class BackupDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Backup copies")
        self.setWindowIcon(QIcon("icons\\backup.png"))
        self.setStyleSheet("""
            QDialog {
                background-color: #6e6e6e; /* Цвет фона */
                color: white; /* Цвет текста */
                border: none; /* Убираем окантовку */
                border-radius: 10px; /* Оставляем скругление углов */
            }
        """)
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        self.backup_btn = QPushButton(QIcon("icons\\backup_create.png"), "Create backup copy")
        self.restore_btn = QPushButton(QIcon("icons\\backup_restore.png"), "Load copy")
        self.backup_btn.setStyleSheet("""
            QPushButton {
                background: #FFA500; /* Оранжевый */
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #FF8C00; /* Темно-оранжевый */
            }
        """)
        self.restore_btn.setStyleSheet("""
            QPushButton {
                background: #FFA500; /* Оранжевый */
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-size: 14px;
            }
            QPushButton:hover {
                background: #FF8C00; /* Темно-оранжевый */
            }
        """)
        self.backup_btn.clicked.connect(self.create_backup)
        self.restore_btn.clicked.connect(self.restore_backup)
        layout.addWidget(self.backup_btn)
        layout.addWidget(self.restore_btn)
        self.setLayout(layout)

    def create_backup(self):
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save backup copy",
            "backup.sql",
            "SQL Files (*.sql)"
        )
        if not path:
            return

        try:
            # Автоматическое определение путей
            pg_dump_path = self.find_pg_bin('pg_dump')
            if not pg_dump_path:
                raise FileNotFoundError("pg_dump не найден!")

            # Формируем команду с добавлением опции --clean
            command = [
                pg_dump_path,
                '--clean',
                '--host', 'localhost',
                '--username', 'postgres',
                '-d', 'kindergarden',
                '-Fp',
                '--file', path
            ]

            # Запуск процесса
            result = subprocess.run(
                command,
                check=True,
                env={**os.environ, 'PGPASSWORD': '7503'},
                shell=False,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                QMessageBox.information(self, "Успех", f"Резервная копия сохранена в:\n{path}")
            else:
                QMessageBox.warning(self, "Ошибка", f"Код: {result.returncode}\n{result.stderr}")

        except subprocess.CalledProcessError as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось создать копию:\n{e.stderr}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Неожиданная ошибка: {str(e)}")


    def restore_backup(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Выбрать резервную копию",
            "",
            "SQL Files (*.sql)"
        )
        if not path:
            return

        try:
            psql_path = self.find_pg_bin('psql')
            if not psql_path:
                raise FileNotFoundError("psql не найден!")

            command = [
                psql_path,
                '-h', '127.0.0.1',
                '-U', 'postgres',
                '-d', 'kindergarden',  # Исправлено
                '-f', path,
            ]

            result = subprocess.run(
                command,
                check=True,
                env={**os.environ, 'PGPASSWORD': 'postgres'},
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
            )

            QMessageBox.information(self, "Успех", "Данные восстановлены!")
            # Обновляем состояние главного окна сразу после восстановления
            if self.parent() and hasattr(self.parent(), 'load_tables'):
                self.parent().load_tables()
                self.parent().show_welcome_screen()
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось восстановить данные:\n{e.stderr}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Неожиданная ошибка: {str(e)}")





    def find_pg_bin(self, tool_name):
        """Находит путь к PostgreSQL утилитам"""
        if sys.platform == "win32":
            base_path = "C:\\Program Files\\PostgreSQL"
            for ver in ["17", "16", "15", "14", "13"]:
                tool_path = os.path.join(base_path, ver, "bin", f"{tool_name}.exe")
                if os.path.exists(tool_path):
                    return tool_path
        else:
            # Для Linux/macOS предполагаем, что утилиты в PATH
            return tool_name

        return None

    def detect_postgresql_version(self):
        """Автоматически определяет путь к PostgreSQL"""
        base_path = r"C:\Program Files\PostgreSQL"
        versions = ["17", "16", "15", "14", "13"]
        for ver in versions:
            pg_path = os.path.join(base_path, ver)
            if os.path.exists(pg_path):
                return pg_path
        return None

class EditRowDialog(QDialog):
    def __init__(self, parent, table_name, row_id=None):
        super().__init__(parent)
        self.table_name = table_name
        self.row_id = row_id
        self.setWindowTitle("Редактирование записи")
        self.setStyleSheet("background-color: #2d3038; color: white;")
        layout = QFormLayout()
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.ExpandingFieldsGrow)
        layout.setContentsMargins(15, 15, 15, 15)
        conn = connect_db()
        if conn:
            cursor = conn.cursor()
            cursor.execute(f"""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name='{table_name}' AND column_name != 'id'
            """)
            self.columns = cursor.fetchall()
            self.inputs = {}
            for col_name, data_type in self.columns:
                le = QLineEdit()
                le.setStyleSheet("padding: 8px;")
                layout.addRow(f"{col_name} ({data_type}):", le)
                self.inputs[col_name] = le
            if row_id:
                cursor.execute(f"SELECT * FROM {table_name} WHERE id = %s", (row_id,))
                row = cursor.fetchone()
                for idx, (col_name, _) in enumerate(self.columns, start=1):
                    self.inputs[col_name].setText(str(row[idx]))
            conn.close()
        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        btn_box.button(QDialogButtonBox.StandardButton.Save).setStyleSheet("background-color: #27ae60; color: white; padding: 6px; border-radius: 4px;")
        btn_box.button(QDialogButtonBox.StandardButton.Cancel).setStyleSheet("background-color: #c0392b; color: white; padding: 6px; border-radius: 4px;")
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)
        layout.addWidget(btn_box)
        self.setLayout(layout)

    def accept(self):
        values = {k: v.text() for k, v in self.inputs.items()}
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()
                if self.row_id:
                    cols = ', '.join([f"{k} = %s" for k in values])
                    query = f'UPDATE kindergarden."{self.table_name}" SET {cols} WHERE id = %s'
                    params = list(values.values()) + [self.row_id]
                else:
                    cols = ', '.join(values.keys())
                    placeholders = ', '.join(['%s'] * len(values))
                    query = f'INSERT INTO kindergarden."{self.table_name}" ({cols}) VALUES ({placeholders})'
                    params = list(values.values())
                cursor.execute(query, params)
                conn.commit()
                super().accept()
            except Exception as e:
                QMessageBox.critical(self, "Ошибка", str(e))
            finally:
                conn.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon("icons\\icon.png"))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

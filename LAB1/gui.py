import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QFileDialog, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QLineEdit, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QComboBox
)

from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from LAB1.main import (
    read_text,
    build_dictionary,
    generate_form,
    add_irregular_verbs,
    load_irregular_verbs,
    save_dictionary_json,
    build_endings, get_stem
)


class MorphologyApp(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Морфологический словарь")
        self.resize(900, 600)

        self.dictionary = {}

        self.init_ui()

    def init_ui(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #eaf4ff;
                font-size: 14px;
            }
            QPushButton {
                background-color: #b7dcff;
                border-radius: 6px;
                padding: 6px;
            }
            QPushButton:hover {
                background-color: #9fcdff;
            }
            QLineEdit, QComboBox {
                background-color: white;
                border-radius: 4px;
                padding: 4px;
            }
        """)

        layout = QVBoxLayout()

        title = QLabel("Автоматизированный морфологический словарь")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)

        # кнопки
        buttons_layout = QHBoxLayout()

        btn_load = QPushButton("Загрузить TXT / RTF")
        btn_load.clicked.connect(self.load_file)

        btn_save = QPushButton("Сохранить словарь")
        btn_save.clicked.connect(self.save_file)

        btn_help = QPushButton("Справка")
        btn_help.clicked.connect(self.show_help)

        buttons_layout.addWidget(btn_load)
        buttons_layout.addWidget(btn_save)
        buttons_layout.addWidget(btn_help)

        layout.addLayout(buttons_layout)

        # фильтр
        filter_layout = QHBoxLayout()

        self.pos_filter = QComboBox()
        self.pos_filter.addItems(["Все", "noun", "verb", "adjective", "adverb"])
        self.pos_filter.currentTextChanged.connect(self.filter_pos)

        filter_layout.addWidget(QLabel("Фильтр части речи:"))
        filter_layout.addWidget(self.pos_filter)

        layout.addLayout(filter_layout)

        # таблица
        self.output = QTableWidget()

        self.output.setColumnCount(5)
        self.output.setHorizontalHeaderLabels(
            ["Лексема", "Часть речи", "Основа", "Форма", "Окончание"]
        )

        self.output.setFont(QFont("Arial", 14))
        self.output.horizontalHeader().setFont(QFont("Arial", 14, QFont.Weight.Bold))

        self.output.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        self.output.verticalHeader().setVisible(False)
        self.output.verticalHeader().setDefaultSectionSize(35)

        layout.addWidget(self.output)

        # генерация + поиск
        gen_layout = QHBoxLayout()

        self.lemma_input = QLineEdit()
        self.lemma_input.setPlaceholderText("Лексема (например: study)")

        self.form_input = QLineEdit()
        self.form_input.setPlaceholderText("Форма (past, plural, gerund...)")

        btn_gen = QPushButton("Сгенерировать форму")
        btn_gen.clicked.connect(self.generate)

        btn_search = QPushButton("Найти")
        btn_search.clicked.connect(self.search_word)

        gen_layout.addWidget(self.lemma_input)
        gen_layout.addWidget(self.form_input)
        gen_layout.addWidget(btn_gen)
        gen_layout.addWidget(btn_search)

        layout.addLayout(gen_layout)

        self.setLayout(layout)

        manage_layout = QHBoxLayout()

        self.new_word_input = QLineEdit()
        self.new_word_input.setPlaceholderText("Новое слово (например: wolf)")

        self.pos_combo = QComboBox()
        self.pos_combo.addItems(["noun", "verb", "adjective", "adverb"])

        btn_add = QPushButton("Добавить слово")
        btn_add.clicked.connect(self.add_word)

        btn_delete = QPushButton("Удалить слово")
        btn_delete.clicked.connect(self.delete_word)

        manage_layout.addWidget(self.new_word_input)
        manage_layout.addWidget(self.pos_combo)
        manage_layout.addWidget(btn_add)
        manage_layout.addWidget(btn_delete)

        layout.addLayout(manage_layout)

    def add_word(self):
        word = self.new_word_input.text().strip().lower()
        pos = self.pos_combo.currentText()

        if not word.isalpha():
            QMessageBox.warning(self, "Ошибка", "Введите корректное слово")
            return

        if word in self.dictionary:
            QMessageBox.warning(self, "Ошибка", "Слово уже есть в словаре")
            return

        stem = get_stem(word, pos)

        self.dictionary[word] = {
            "lemma": word,
            "stem": stem,
            "pos": pos,
            "endings": build_endings(pos)
        }

        self.show_dictionary()
        self.new_word_input.clear()

    def delete_word(self):
        word = self.new_word_input.text().strip().lower()

        if word not in self.dictionary:
            QMessageBox.warning(self, "Ошибка", "Слово не найдено")
            return

        del self.dictionary[word]

        self.show_dictionary()
        self.new_word_input.clear()

    # загрузка текста
    def load_file(self):

        path, _ = QFileDialog.getOpenFileName(
            self, "Выбор файла", "", "Text files (*.txt *.rtf)"
        )

        if not path:
            return

        try:

            text = read_text(path)

            self.dictionary = build_dictionary(text)

            irregulars = load_irregular_verbs()
            add_irregular_verbs(self.dictionary, irregulars)

            self.show_dictionary()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    # показать словарь
    def show_dictionary(self):

        self.output.setRowCount(0)

        row = 0

        for lex in self.dictionary.values():

            start_row = row

            forms = lex["forms"] if lex.get("irregular") else lex["endings"]

            for form, value in forms.items():

                self.output.insertRow(row)

                self.output.setItem(row, 3, QTableWidgetItem(form))
                self.output.setItem(row, 4, QTableWidgetItem(str(value)))

                row += 1

            rows_count = row - start_row

            lemma_item = QTableWidgetItem(lex["lemma"])
            font = QFont("Arial", 14)
            font.setBold(True)
            lemma_item.setFont(font)

            self.output.setItem(start_row, 0, lemma_item)
            self.output.setItem(start_row, 1, QTableWidgetItem(lex["pos"]))
            if lex.get("irregular"):
                stem = "irregular"
            else:
                stem = lex.get("stem", "irregular")

            self.output.setItem(start_row, 2, QTableWidgetItem(stem))

            if rows_count > 1:
                self.output.setSpan(start_row, 0, rows_count, 1)
                self.output.setSpan(start_row, 1, rows_count, 1)
                self.output.setSpan(start_row, 2, rows_count, 1)

    # поиск
    def search_word(self):

        word = self.lemma_input.text().strip().lower()

        if not word:
            self.show_dictionary()
            return

        self.output.setRowCount(0)

        row = 0

        for lex in self.dictionary.values():

            if word not in lex["lemma"]:
                continue

            start_row = row

            forms = lex["forms"] if lex.get("irregular") else lex["endings"]

            for form, value in forms.items():

                self.output.insertRow(row)

                self.output.setItem(row, 3, QTableWidgetItem(form))
                self.output.setItem(row, 4, QTableWidgetItem(str(value)))

                row += 1

            rows_count = row - start_row

            lemma_item = QTableWidgetItem(lex["lemma"])
            font = QFont("Arial", 14)
            font.setBold(True)
            lemma_item.setFont(font)

            self.output.setItem(start_row, 0, lemma_item)
            self.output.setItem(start_row, 1, QTableWidgetItem(lex["pos"]))
            if lex.get("irregular"):
                stem = "irregular"
            else:
                stem = lex.get("stem", "irregular")

            self.output.setItem(start_row, 2, QTableWidgetItem(stem))

            if rows_count > 1:
                self.output.setSpan(start_row, 0, rows_count, 1)
                self.output.setSpan(start_row, 1, rows_count, 1)
                self.output.setSpan(start_row, 2, rows_count, 1)

    # фильтр части речи
    def filter_pos(self):

        pos = self.pos_filter.currentText()

        if pos == "Все":
            self.show_dictionary()
            return

        self.output.setRowCount(0)

        row = 0

        for lex in self.dictionary.values():

            if lex["pos"] != pos:
                continue

            start_row = row

            forms = lex["forms"] if lex.get("irregular") else lex["endings"]

            for form, value in forms.items():

                self.output.insertRow(row)

                self.output.setItem(row, 3, QTableWidgetItem(form))
                self.output.setItem(row, 4, QTableWidgetItem(str(value)))

                row += 1

            rows_count = row - start_row

            lemma_item = QTableWidgetItem(lex["lemma"])
            font = QFont("Arial", 14)
            font.setBold(True)
            lemma_item.setFont(font)

            self.output.setItem(start_row, 0, lemma_item)
            self.output.setItem(start_row, 1, QTableWidgetItem(lex["pos"]))
            if lex.get("irregular"):
                stem = "irregular"
            else:
                stem = lex.get("stem", "irregular")

            self.output.setItem(start_row, 2, QTableWidgetItem(stem))

            if rows_count > 1:
                self.output.setSpan(start_row, 0, rows_count, 1)
                self.output.setSpan(start_row, 1, rows_count, 1)
                self.output.setSpan(start_row, 2, rows_count, 1)

    # генерация формы
    def generate(self):

        lemma = self.lemma_input.text().strip()
        form = self.form_input.text().strip()

        if lemma not in self.dictionary:
            QMessageBox.warning(self, "Ошибка", "Лексема не найдена")
            return

        try:

            result = generate_form(self.dictionary[lemma], form)

            QMessageBox.information(
                self, "Результат", f"{lemma} → {result}"
            )

        except Exception as e:
            QMessageBox.warning(self, "Ошибка", str(e))


    # сохранение словаря
    def save_file(self):
        if not self.dictionary:
            QMessageBox.warning(self, "Ошибка", "Словарь пуст")
            return

        try:

            save_dictionary_json(self.dictionary, "dictionary.json")

            QMessageBox.information(self, "Готово", "Словарь сохранён")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    # справка
    def show_help(self):

        help_text = """
Программа строит морфологический словарь английского языка на основе текста.

• Загрузить TXT/RTF — построить словарь  
• Просматривать и редактировать слова прямо в таблице  
• Генерировать формы: ввести лексему и форму  
  Доступные формы:

  – Существительные (noun): singular, plural  
  – Глаголы (verb): present, 3sg, past, gerund  
  – Прилагательные (adjective): base, comparative, superlative  
  – Наречия (adverb): base, comparative, superlative  

• Сохранить словарь с изменениями  
"""

        QMessageBox.information(self, "Справка", help_text)


if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setFont(QFont("Arial", 16))

    window = MorphologyApp()
    window.show()

    sys.exit(app.exec())
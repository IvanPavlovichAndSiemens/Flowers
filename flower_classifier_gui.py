import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import requests
from io import BytesIO
import os
import threading
import webbrowser

from flower_classifier import FlowerClassifier


class FlowerClassifierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌸 Класифікатор квітів v1.0")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f8ff')

        # Завантаження моделі
        self.model = None
        self.classifier = None
        self.load_model()

        # Поточне зображення
        self.current_image = None
        self.image_path = None
        self.image_url = None

        # Створення інтерфейсу
        self.setup_ui()

    def load_model(self):
        """Завантаження моделі у фоновому режимі"""
        self.model = None

        # Пошук моделей
        model_files = [f for f in os.listdir('.') if f.endswith('.h5')]
        if model_files:
            model_path = model_files[-1]
            try:
                self.classifier = FlowerClassifier(model_path)
                self.model = model_path
                print(f"✅ Модель завантажена: {model_path}")
            except Exception as e:
                print(f"❌ Помилка завантаження моделі: {e}")

    def setup_ui(self):
        """Налаштування інтерфейсу користувача"""

        # Верхня панель
        top_frame = tk.Frame(self.root, bg='#e6f7ff', height=60)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        # Заголовок
        title_label = tk.Label(top_frame, text="🌸 КЛАСИФІКАТОР КВІТІВ",
                               font=('Arial', 18, 'bold'),
                               bg='#e6f7ff', fg='#2c3e50')
        title_label.pack(side=tk.LEFT, padx=20, pady=10)

        # Інформація про модель
        model_info = f"Модель: {self.model if self.model else 'Не завантажена'}"
        model_label = tk.Label(top_frame, text=model_info,
                               font=('Arial', 10),
                               bg='#e6f7ff', fg='#7f8c8d')
        model_label.pack(side=tk.RIGHT, padx=20, pady=10)

        # Основний контейнер
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg='#ffffff')
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Ліва панель - зображення
        self.left_frame = tk.Frame(main_container, bg='#ffffff')
        main_container.add(self.left_frame, width=500)

        # Права панель - результати
        self.right_frame = tk.Frame(main_container, bg='#f8f9fa')
        main_container.add(self.right_frame, width=500)

        # Налаштування лівої панелі
        self.setup_left_panel()

        # Налаштування правої панелі
        self.setup_right_panel()

        # Нижня панель - кнопки
        self.setup_bottom_panel()

    def setup_left_panel(self):
        """Налаштування панелі зображення"""

        # Заголовок
        img_title = tk.Label(self.left_frame, text="📷 ЗОБРАЖЕННЯ",
                             font=('Arial', 14, 'bold'),
                             bg='#ffffff', fg='#2c3e50')
        img_title.pack(pady=(20, 10))

        # Контейнер для зображення
        self.image_container = tk.Frame(self.left_frame, bg='#e8f4f8',
                                        relief=tk.SUNKEN, borderwidth=2)
        self.image_container.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # Мітка для зображення
        self.image_label = tk.Label(self.image_container,
                                    text="Зображення не завантажено\n\nНатисніть кнопку 'Завантажити зображення'\nабо вставте URL посилання",
                                    font=('Arial', 11),
                                    bg='#e8f4f8', fg='#7f8c8d',
                                    justify=tk.CENTER)
        self.image_label.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # Інформація про зображення
        self.image_info_label = tk.Label(self.left_frame,
                                         text="",
                                         font=('Arial', 9),
                                         bg='#ffffff', fg='#7f8c8d')
        self.image_info_label.pack(pady=(0, 10))

    def setup_right_panel(self):
        """Налаштування панелі результатів"""

        # Заголовок
        result_title = tk.Label(self.right_frame, text="📊 РЕЗУЛЬТАТИ АНАЛІЗУ",
                                font=('Arial', 14, 'bold'),
                                bg='#f8f9fa', fg='#2c3e50')
        result_title.pack(pady=(20, 10))

        # Основний результат
        self.result_frame = tk.Frame(self.right_frame, bg='#ffffff',
                                     relief=tk.RAISED, borderwidth=1)
        self.result_frame.pack(padx=20, pady=10, fill=tk.X)

        self.result_label = tk.Label(self.result_frame,
                                     text="Завантажте зображення для аналізу",
                                     font=('Arial', 12),
                                     bg='#ffffff', fg='#7f8c8d',
                                     justify=tk.LEFT, wraplength=450)
        self.result_label.pack(padx=15, pady=15)

        # Детальна інформація
        detail_frame = tk.LabelFrame(self.right_frame, text="📋 ДЕТАЛЬНА ІНФОРМАЦІЯ",
                                     font=('Arial', 11, 'bold'),
                                     bg='#f8f9fa', fg='#2c3e50')
        detail_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # Створення TreeView для детальної інформації
        columns = ('rank', 'description', 'confidence', 'type', 'condition')
        self.tree = ttk.Treeview(detail_frame, columns=columns, show='headings', height=8)

        # Налаштування стовпців
        self.tree.heading('rank', text='№')
        self.tree.heading('description', text='Опис')
        self.tree.heading('confidence', text='Впевненість')
        self.tree.heading('type', text='Тип')
        self.tree.heading('condition', text='Стан')

        self.tree.column('rank', width=40, anchor=tk.CENTER)
        self.tree.column('description', width=150)
        self.tree.column('confidence', width=80, anchor=tk.CENTER)
        self.tree.column('type', width=80, anchor=tk.CENTER)
        self.tree.column('condition', width=80, anchor=tk.CENTER)

        # Scrollbar
        scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0), pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)

        # Інформація про модель
        self.model_info_label = tk.Label(self.right_frame,
                                         text=f"Модель: {self.model if self.model else 'Не завантажена'}",
                                         font=('Arial', 9),
                                         bg='#f8f9fa', fg='#7f8c8d')
        self.model_info_label.pack(pady=(10, 20))

    def setup_bottom_panel(self):
        """Налаштування нижньої панелі з кнопками"""

        bottom_frame = tk.Frame(self.root, bg='#e6f7ff', height=80)
        bottom_frame.pack(fill=tk.X, padx=10, pady=10)

        # Кнопка завантаження з файлу
        load_btn = tk.Button(bottom_frame, text="📁 Завантажити зображення",
                             font=('Arial', 11),
                             bg='#3498db', fg='white',
                             activebackground='#2980b9',
                             padx=20, pady=10,
                             command=self.load_image_from_file)
        load_btn.pack(side=tk.LEFT, padx=10)

        # Кнопка завантаження з URL
        url_btn = tk.Button(bottom_frame, text="🌐 Завантажити з URL",
                            font=('Arial', 11),
                            bg='#2ecc71', fg='white',
                            activebackground='#27ae60',
                            padx=20, pady=10,
                            command=self.load_image_from_url)
        url_btn.pack(side=tk.LEFT, padx=10)

        # Кнопка аналізу
        analyze_btn = tk.Button(bottom_frame, text="🔍 Аналізувати зображення",
                                font=('Arial', 11, 'bold'),
                                bg='#e74c3c', fg='white',
                                activebackground='#c0392b',
                                padx=20, pady=10,
                                command=self.analyze_image)
        analyze_btn.pack(side=tk.LEFT, padx=10)

        # Кнопка очищення
        clear_btn = tk.Button(bottom_frame, text="🗑️ Очистити",
                              font=('Arial', 11),
                              bg='#95a5a6', fg='white',
                              activebackground='#7f8c8d',
                              padx=20, pady=10,
                              command=self.clear_all)
        clear_btn.pack(side=tk.RIGHT, padx=10)

        # Кнопка довідки
        help_btn = tk.Button(bottom_frame, text="❓ Допомога",
                             font=('Arial', 11),
                             bg='#9b59b6', fg='white',
                             activebackground='#8e44ad',
                             padx=20, pady=10,
                             command=self.show_help)
        help_btn.pack(side=tk.RIGHT, padx=10)

    def load_image_from_file(self):
        """Завантаження зображення з файлової системи"""
        file_types = [
            ("Зображення", "*.jpg *.jpeg *.png *.bmp *.gif"),
            ("Усі файли", "*.*")
        ]

        file_path = filedialog.askopenfilename(
            title="Виберіть зображення",
            filetypes=file_types
        )

        if file_path:
            self.load_and_display_image(file_path, source="file")

    def load_image_from_url(self):
        """Завантаження зображення з URL"""
        # Створення діалогового вікна для введення URL
        url_dialog = tk.Toplevel(self.root)
        url_dialog.title("Завантажити зображення з URL")
        url_dialog.geometry("500x150")
        url_dialog.configure(bg='#f0f8ff')

        # Центрування вікна
        url_dialog.transient(self.root)
        url_dialog.grab_set()

        # Мітка
        tk.Label(url_dialog, text="Введіть URL зображення:",
                 font=('Arial', 11), bg='#f0f8ff').pack(pady=10)

        # Поле введення
        url_entry = tk.Entry(url_dialog, width=60, font=('Arial', 10))
        url_entry.pack(pady=5, padx=20)
        url_entry.focus()

        # Приклад URL
        tk.Label(url_dialog, text="Приклад: https://example.com/flower.jpg",
                 font=('Arial', 8), bg='#f0f8ff', fg='#7f8c8d').pack(pady=5)

        # Функція завантаження
        def load_url():
            url = url_entry.get().strip()
            if url:
                url_dialog.destroy()
                threading.Thread(target=self.download_and_display_image, args=(url,)).start()

        # Кнопки
        btn_frame = tk.Frame(url_dialog, bg='#f0f8ff')
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Завантажити",
                  command=load_url,
                  bg='#2ecc71', fg='white',
                  padx=15).pack(side=tk.LEFT, padx=5)

        tk.Button(btn_frame, text="Скасувати",
                  command=url_dialog.destroy,
                  bg='#95a5a6', fg='white',
                  padx=15).pack(side=tk.LEFT, padx=5)

        # Обробка натискання Enter
        url_entry.bind('<Return>', lambda e: load_url())

    def download_and_display_image(self, url):
        """Завантаження та відображення зображення з URL"""
        try:
            # Показати індикатор завантаження
            self.show_loading("Завантаження зображення...")

            # Завантажити зображення
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # Конвертувати в об'єкт Image
            image_data = BytesIO(response.content)
            img = Image.open(image_data)

            # Зберегти тимчасово
            temp_path = "temp_downloaded_image.jpg"
            img.save(temp_path)

            # Відобразити
            self.root.after(0, lambda: self.load_and_display_image(temp_path, source="url", url=url))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Помилка",
                                                            f"Не вдалося завантажити зображення:\n{str(e)}"))
        finally:
            self.root.after(0, self.hide_loading)

    def load_and_display_image(self, image_path, source="file", url=None):
        """Завантаження та відображення зображення"""
        try:
            # Завантажити зображення
            img = Image.open(image_path)

            # Зберегти шлях
            self.image_path = image_path
            self.image_url = url if source == "url" else None

            # Оновити інформацію про зображення
            file_name = os.path.basename(image_path)
            file_size = os.path.getsize(image_path) / 1024  # KB
            img_info = f"{file_name} | {img.size[0]}×{img.size[1]} | {file_size:.1f} KB"
            if source == "url":
                img_info += " | Завантажено з інтернету"

            # Змінити розмір для відображення
            display_size = (450, 350)
            img.thumbnail(display_size, Image.Resampling.LANCZOS)

            # Конвертувати для Tkinter
            photo = ImageTk.PhotoImage(img)

            # Оновити інтерфейс
            self.current_image = photo
            self.image_label.config(image=photo, text="")
            self.image_info_label.config(text=img_info)

            # Оновити інформацію про модель
            if self.model:
                model_info = f"Модель: {self.model} | Готово до аналізу"
                self.model_info_label.config(text=model_info)

        except Exception as e:
            messagebox.showerror("Помилка", f"Не вдалося завантажити зображення:\n{str(e)}")

    def analyze_image(self):
        """Аналіз зображення"""
        if not self.classifier:
            messagebox.showerror("Помилка", "Модель не завантажена!")
            return

        if not self.image_path or not os.path.exists(self.image_path):
            messagebox.showerror("Помилка", "Спочатку завантажте зображення!")
            return

        # Показати індикатор завантаження
        self.show_loading("Аналіз зображення...")

        # Запустити аналіз у окремому потоці
        threading.Thread(target=self._analyze_image_thread).start()

    def _analyze_image_thread(self):
        """Аналіз зображення у фоновому потоці"""
        try:
            # Виконати аналіз
            result = self.classifier.predict(self.image_path, top_n=5)

            # Оновити інтерфейс у головному потоці
            self.root.after(0, lambda: self.display_results(result))

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Помилка",
                                                            f"Помилка під час аналізу:\n{str(e)}"))
        finally:
            self.root.after(0, self.hide_loading)

    def display_results(self, result):
        """Відображення результатів аналізу"""
        if not result.get('success'):
            messagebox.showerror("Помилка", result.get('error', 'Невідома помилка'))
            return

        best = result['best_result']

        # Оновити основний результат
        result_text = f"🌺 {best['description_ua']}\n\n"
        result_text += f"🎯 Впевненість: {best['confidence_percent']}\n"
        result_text += f"🏷️  Клас: {best['class']}"

        if best['flower_type'] != 'unknown':
            result_text += f"\n🌹 Тип: {best['flower_type']}"
            result_text += f"\n⚡ Стан: {best['condition']}"

        self.result_label.config(text=result_text, fg='#2c3e50')

        # Очистити TreeView
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Додати результати до TreeView
        for r in result['top_results']:
            self.tree.insert('', 'end', values=(
                r['rank'],
                r['description_ua'],
                r['confidence_percent'],
                r['flower_type'],
                r['condition']
            ))

        # Змінити колір рядків залежно від впевненості
        for i, item in enumerate(self.tree.get_children()):
            values = self.tree.item(item, 'values')
            confidence = float(values[2].strip('%')) / 100

            if confidence > 0.7:
                self.tree.tag_configure('high', background='#d5f4e6')
                self.tree.item(item, tags=('high',))
            elif confidence > 0.3:
                self.tree.tag_configure('medium', background='#fffacd')
                self.tree.item(item, tags=('medium',))
            else:
                self.tree.tag_configure('low', background='#ffe4e1')
                self.tree.item(item, tags=('low',))

        # Оновити інформацію про модель
        model_info = f"Модель: {self.model} | Розмір: {result['model_input_size'][0]}x{result['model_input_size'][1]}"
        self.model_info_label.config(text=model_info)

        # Показати сповіщення про успіх
        messagebox.showinfo("Успіх", "Аналіз завершено успішно!")

    def clear_all(self):
        """Очищення всіх даних"""
        self.current_image = None
        self.image_path = None
        self.image_url = None

        # Скинути зображення
        self.image_label.config(image='',
                                text="Зображення не завантажено\n\nНатисніть кнопку 'Завантажити зображення'\nабо вставте URL посилання")
        self.image_info_label.config(text="")

        # Скинути результати
        self.result_label.config(text="Завантажте зображення для аналізу", fg='#7f8c8d')

        # Очистити TreeView
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Оновити інформацію про модель
        model_info = f"Модель: {self.model if self.model else 'Не завантажена'}"
        self.model_info_label.config(text=model_info)

    def show_loading(self, message="Завантаження..."):
        """Показати індикатор завантаження"""
        self.loading_window = tk.Toplevel(self.root)
        self.loading_window.title("Завантаження")
        self.loading_window.geometry("300x100")
        self.loading_window.configure(bg='#f0f8ff')

        # Центрування
        self.loading_window.transient(self.root)
        self.loading_window.grab_set()

        # Мітка
        tk.Label(self.loading_window, text=message,
                 font=('Arial', 11), bg='#f0f8ff').pack(expand=True)

        # Progress bar
        self.progress = ttk.Progressbar(self.loading_window, mode='indeterminate')
        self.progress.pack(pady=10, padx=20, fill=tk.X)
        self.progress.start(10)

        # Центрування вікна
        self.center_window(self.loading_window)

    def hide_loading(self):
        """Приховати індикатор завантаження"""
        if hasattr(self, 'loading_window') and self.loading_window:
            self.progress.stop()
            self.loading_window.destroy()

    def center_window(self, window):
        """Центрування вікна"""
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')

    def show_help(self):
        """Показати довідку"""
        help_text = """
        🌸 КЛАСИФІКАТОР КВІТІВ - ДОВІДКА

        1. ЗАВАНТАЖЕННЯ ЗОБРАЖЕННЯ:
           - Натисніть "📁 Завантажити зображення" для вибору файлу з комп'ютера
           - Або "🌐 Завантажити з URL" для завантаження з інтернету

        2. АНАЛІЗ:
           - Натисніть "🔍 Аналізувати зображення" для класифікації

        3. РЕЗУЛЬТАТИ:
           - Основний результат показується у верхній частині
           - Детальні результати - у таблиці

        4. КЛАСИФІКАЦІЯ:
           - Модель розпізнає 12 класів квітів:
             • Червона троянда (свіжа, зів'яла, засохла)
             • Біла троянда (свіжа, зів'яла, засохла)
             • Рожева троянда (свіжа, зів'яла, засохла)
             • Тюльпан (свіжий, зів'ялий, засохлий)

        5. ТЕХНІЧНІ ВИМОГИ:
           - Підтримуються формати: JPG, JPEG, PNG, BMP, GIF
           - Рекомендований розмір зображення: відповідно до моделі

        Для питань: переконайтесь, що модель навчена та завантажена.
        """

        help_window = tk.Toplevel(self.root)
        help_window.title("Довідка")
        help_window.geometry("500x500")
        help_window.configure(bg='#f0f8ff')

        # Текст довідки
        text_widget = tk.Text(help_window, wrap=tk.WORD,
                              font=('Arial', 10),
                              bg='#f0f8ff', fg='#2c3e50',
                              padx=20, pady=20)
        text_widget.insert(1.0, help_text)
        text_widget.config(state=tk.DISABLED)
        text_widget.pack(fill=tk.BOTH, expand=True)

        # Кнопка закриття
        tk.Button(help_window, text="Закрити",
                  command=help_window.destroy,
                  bg='#3498db', fg='white',
                  padx=20).pack(pady=10)

        self.center_window(help_window)


def main():
    """Головна функція"""
    root = tk.Tk()
    app = FlowerClassifierApp(root)

    # Центрування головного вікна
    app.center_window(root)

    # Запуск головного циклу
    root.mainloop()


if __name__ == "__main__":
    main()
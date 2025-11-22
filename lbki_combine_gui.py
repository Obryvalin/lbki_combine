# lbki_gui.py
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from lbki_combine import combine_csv, validate_files
import threading

class LBKIGui:
    def __init__(self, root):
        self.root = root
        self.root.title("LBKI_COMBINE — CSV склейщик")
        self.root.geometry("600x500")
        self.files = []

        self.setup_ui()

    def setup_ui(self):
        # Кнопки
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10, fill='x', padx=20)

        tk.Button(btn_frame, text="➕ Добавить файлы", command=self.add_files).pack(side='left', padx=5)
        tk.Button(btn_frame, text="🗑️ Очистить", command=self.clear_files).pack(side='left', padx=5)

        # Список файлов
        tk.Label(self.root, text="Файлы для объединения:").pack(anchor='w', padx=20)
        self.listbox = tk.Listbox(self.root, height=10)
        self.listbox.pack(fill='both', expand=True, padx=20, pady=5)

        # Опции
        opt_frame = tk.Frame(self.root)
        opt_frame.pack(pady=10, fill='x', padx=20)

        tk.Label(opt_frame, text="Режим:").pack(anchor='w')
        self.mode_var = tk.StringVar(value='union')
        ttk.Combobox(opt_frame, textvariable=self.mode_var,
                     values=['union', 'intersect'], state='readonly').pack(fill='x')

        # Выходной файл
        tk.Label(self.root, text="Имя выходного файла:").pack(anchor='w', padx=20)
        self.output_entry = tk.Entry(self.root)
        self.output_entry.insert(0, "combined.csv")
        self.output_entry.pack(fill='x', padx=20, pady=5)

        # Кнопка запуска
        tk.Button(self.root, text="🚀 Запустить объединение", bg="#007ACC", fg="white",
                  font=("Arial", 10, "bold"), command=self.start_combine).pack(pady=20)

        # Прогресс
        self.progress = ttk.Progressbar(self.root, mode='indeterminate')
        self.progress.pack(fill='x', padx=20, pady=5)

    def add_files(self):
        paths = filedialog.askopenfilenames(
            title="Выберите CSV файлы",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        for p in paths:
            if p not in self.files:
                self.files.append(p)
                self.listbox.insert(tk.END, p)

    def clear_files(self):
        self.listbox.delete(0, tk.END)
        self.files.clear()

    def start_combine(self):
        if not self.files:
            messagebox.showwarning("Предупреждение", "Нет файлов для обработки!")
            return

        output = self.output_entry.get().strip()
        if not output:
            messagebox.showerror("Ошибка", "Введите имя выходного файла!")
            return

        mode = self.mode_var.get()

        # Поток для выполнения
        thread = threading.Thread(target=self.run_combine, args=(output, mode), daemon=True)
        thread.start()
        self.progress.start()

    def run_combine(self, output, mode):
        try:
            valid, errors = validate_files(self.files)
            if errors:
                err_msg = "\n".join(errors)
                self.root.after(0, lambda: messagebox.showwarning("Предупреждение", err_msg))

            if not valid:
                self.root.after(0, lambda: messagebox.showerror("Ошибка", "Нет валидных файлов"))
                self.root.after(0, lambda: self.progress.stop())
                return

            cols, rows = combine_csv(valid, output, mode)
            self.root.after(0, lambda: messagebox.showinfo(
                "Готово!",
                f"Объединено!\nКолонок: {cols}\nСтрок: {rows}\nФайл: {output}"
            ))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Ошибка", str(e)))
        finally:
            self.root.after(0, lambda: self.progress.stop())


def gui_main():
    root = tk.Tk()
    app = LBKIGui(root)
    root.mainloop()
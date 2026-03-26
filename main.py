import tkinter as tk
from datetime import datetime

class ModelApp:
    def __init__(self):
        self.events = []
        self.notify = lambda events: None

    def add_event(self, event):
        time = datetime.now().strftime("%H:%M:%S")
        self.events.append(f"[{time}] {event}")
        self.notify(self.events)

    def clear_events(self):
        self.events.clear()
        self.notify(self.events)


class BarMenu(tk.Menu):
    def __init__(self, master):
        super().__init__(master, tearoff=0)
        master.config(menu=self)

        self.on_menu = lambda cmd: None

        # ===== FILE =====
        file_menu = tk.Menu(self, tearoff=0)
        self.add_cascade(label="File", menu=file_menu)

        file_menu.add_command(label="New\tCtrl+N",
                              command=lambda: self.handle("New"))
        file_menu.add_command(label="Open\tCtrl+O",
                              command=lambda: self.handle("Open"))

        # Submenu
        recent_menu = tk.Menu(file_menu, tearoff=0)
        file_menu.add_cascade(label="Recent Files", menu=recent_menu)

        recent_menu.add_command(label="file1.txt",
                                command=lambda: self.handle("Recent:file1.txt"))
        recent_menu.add_command(label="file2.txt",
                                command=lambda: self.handle("Recent:file2.txt"))

        file_menu.add_separator()

        file_menu.add_command(label="Save\tCtrl+S",
                              command=lambda: self.handle("Save"))

        file_menu.add_separator()

        file_menu.add_command(label="Exit\tAlt+F4",
                              command=lambda: self.handle("Exit"))

        # ===== FORMAT (Radio) =====
        format_menu = tk.Menu(self, tearoff=0)
        self.add_cascade(label="Format", menu=format_menu)

        self.radio_var = tk.StringVar(value="Default")
        for val in ["Default", "Short", "Detailed"]:
            format_menu.add_radiobutton(
                label=val,
                variable=self.radio_var,
                value=val,
                command=lambda v=val: self.handle(f"Format:{v}")
            )

        options_menu = tk.Menu(self, tearoff=0)
        self.add_cascade(label="Options", menu=options_menu)

        self.check_var = tk.BooleanVar(value=True)
        options_menu.add_checkbutton(
            label="Enable logging",
            variable=self.check_var,
            command=lambda: self.handle(f"Logging:{self.check_var.get()}")
        )

        self.add_command(label="About",
                         command=lambda: self.handle("About"))

        master.bind("<Control-n>", lambda e: self.handle("New"))
        master.bind("<Control-o>", lambda e: self.handle("Open"))
        master.bind("<Control-s>", lambda e: self.handle("Save"))
        master.bind("<Alt-F4>", lambda e: self.handle("Exit"))

    def handle(self, cmd):
        self.on_menu(f"BarMenu -> {cmd}")


class PopupMenu(tk.Menu):
    def __init__(self, master):
        super().__init__(master, tearoff=0)

        self.on_menu = lambda cmd: None

        self.add_command(label="Cut\tCtrl+X",
                         command=lambda: self.handle("Cut"))
        self.add_command(label="Copy\tCtrl+C",
                         command=lambda: self.handle("Copy"))
        self.add_command(label="Paste\tCtrl+V",
                         command=lambda: self.handle("Paste"))

        self.add_separator()

        self.add_command(label="Clear log",
                         command=lambda: self.handle("Clear"))

        master.bind("<Control-x>", lambda e: self.handle("Cut"))
        master.bind("<Control-c>", lambda e: self.handle("Copy"))
        master.bind("<Control-v>", lambda e: self.handle("Paste"))

    def handle(self, cmd):
        self.on_menu(f"PopupMenu -> {cmd}")

    def show(self, event):
        self.tk_popup(event.x_root, event.y_root)
        self.grab_release()


class ViewApp(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.pack(fill="both", expand=True)

        self.bar_menu = BarMenu(master)
        self.popup_menu = PopupMenu(master)

        self.text = tk.Text(
            self,
            bg="black",          # чорний фон
            fg="lime",           # яскравий текст
            insertbackground="white",  # курсор
            font=("Consolas", 11)
        )
        self.text.pack(fill="both", expand=True, padx=5, pady=5)

        self.text.bind("<Button-3>", self.popup_menu.show)

    def update_log(self, events):
        self.text.delete(1.0, tk.END)
        for event in events:
            self.text.insert(tk.END, event + "\n")


class ControllerApp:
    def __init__(self, root):
        self.model = ModelApp()
        self.view = ViewApp(root)

        self.model.notify = self.view.update_log

        self.view.bar_menu.on_menu = self.handle_event
        self.view.popup_menu.on_menu = self.handle_event

    def handle_event(self, event):
        if "Exit" in event:
            root.quit()
        elif "Clear" in event:
            self.model.clear_events()
        else:
            self.model.add_event(event)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Event Log Viewer")
    root.geometry("600x400")

    app = ControllerApp(root)
    root.mainloop()
    
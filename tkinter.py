import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta

class SimpleDatePicker(tk.Toplevel):
    def __init__(self, parent, x=100, y=100, callback=None):
        super().__init__(parent)
        self.callback = callback  # función que recibe la fecha seleccionada
        self.title("Selecciona Fecha")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Posicionar cerca del padre
        self.geometry(f"+{x}+{y}")

        # Fecha mostrada inicialmente: hoy
        self.current_date = datetime.now()

        self.header = ttk.Frame(self)
        self.header.pack(padx=10, pady=5)

        self.btn_prev = ttk.Button(self.header, text="<", width=3, command=self.on_prev_month)
        self.btn_prev.grid(row=0, column=0)

        self.lbl_month = ttk.Label(self.header, text="", width=15, anchor="center")
        self.lbl_month.grid(row=0, column=1, columnspan=5)

        self.btn_next = ttk.Button(self.header, text=">", width=3, command=self.on_next_month)
        self.btn_next.grid(row=0, column=6)

        self.days_frame = ttk.Frame(self)
        self.days_frame.pack(padx=10, pady=5)

        # Nombres de los días
        days = ["Lun","Mar","Mie","Jue","Vie","Sab","Dom"]
        for i, d in enumerate(days):
            lbl = ttk.Label(self.days_frame, text=d, width=4, anchor="center")
            lbl.grid(row=0, column=i)

        # Botones de días (se llenarán dinámicamente)
        self.day_buttons = []
        for r in range(1,7):  # hasta 6 filas para abarcar todos los meses
            row_buttons = []
            for c in range(7):
                btn = ttk.Button(self.days_frame, text="", width=4, command=lambda d=(r,c): self.on_day(d))
                btn.grid(row=r, column=c, padx=1, pady=1)
                row_buttons.append(btn)
            self.day_buttons.append(row_buttons)

        self.update_calendar()

    def update_calendar(self):
        # Actualiza la cabecera de mes
        mes_nombre = self.current_date.strftime("%B %Y")
        self.lbl_month.config(text=mes_nombre)

        # fecha del primer día del mes
        first_day = self.current_date.replace(day=1)
        # día de la semana (lunes=0)
        start_day = first_day.weekday()
        # cuántos días hay en ese mes
        # para saber usar el siguiente mes y restar un día
        if self.current_date.month == 12:
            next_month = first_day.replace(year=self.current_date.year+1, month=1, day=1)
        else:
            next_month = first_day.replace(month=self.current_date.month+1, day=1)
        days_in_month = (next_month - timedelta(days=1)).day

        # limpiar todos los botones
        for r in range(6):
            for c in range(7):
                btn = self.day_buttons[r][c]
                btn.config(text="", state="disabled")

        # poner los días
        day_num = 1
        row = 0
        col = start_day
        while day_num <= days_in_month:
            btn = self.day_buttons[row][col]
            btn.config(text=str(day_num), state="normal")
            # Puedes distinguir el día de hoy con otro color, si quieres
            day_num += 1
            col += 1
            if col > 6:
                col = 0
                row += 1

    def on_prev_month(self):
        month = self.current_date.month - 1
        year = self.current_date.year
        if month < 1:
            month = 12
            year -= 1
        self.current_date = self.current_date.replace(year=year, month=month)
        self.update_calendar()

    def on_next_month(self):
        month = self.current_date.month + 1
        year = self.current_date.year
        if month > 12:
            month = 1
            year += 1
        self.current_date = self.current_date.replace(year=year, month=month)
        self.update_calendar()

    def on_day(self, pos):
        r, c = pos
        btn = self.day_buttons[r][c]
        dia = btn["text"]
        if dia:
            fecha_seleccionada = self.current_date.replace(day=int(dia))
            if self.callback:
                self.callback(fecha_seleccionada.strftime("%Y-%m-%d"))
            self.destroy()

# Ejemplo de uso dentro de una ventana principal
class AgendaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Agenda sólo Python")
        self.geometry("500x400")

        # Treeview para eventos
        self.tree = ttk.Treeview(self, columns=("Fecha","Hora","Descripcion"), show="headings")
        self.tree.heading("Fecha", text="Fecha")
        self.tree.heading("Hora", text="Hora")
        self.tree.heading("Descripcion", text="Descripción")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Frame de entradas
        frm = ttk.Frame(self)
        frm.pack(padx=10, pady=5, fill="x")

        ttk.Label(frm, text="Fecha:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_fecha = ttk.Entry(frm)
        self.entry_fecha.grid(row=0, column=1, padx=5, pady=5)
        self.btn_pick = ttk.Button(frm, text="📅", width=3, command=self.show_date_picker)
        self.btn_pick.grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(frm, text="Hora (HH:MM):").grid(row=0, column=3, padx=5, pady=5)
        self.entry_hora = ttk.Entry(frm)
        self.entry_hora.grid(row=0, column=4, padx=5, pady=5)

        ttk.Label(frm, text="Descripción:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_desc = ttk.Entry(frm, width=40)
        self.entry_desc.grid(row=1, column=1, columnspan=4, padx=5, pady=5)

        # Frame de botones
        btn_frm = ttk.Frame(self)
        btn_frm.pack(pady=10)
        ttk.Button(btn_frm, text="Agregar Evento", command=self.agregar_evento).pack(side="left", padx=5)
        ttk.Button(btn_frm, text="Eliminar Seleccionado", command=self.eliminar_evento).pack(side="left", padx=5)
        ttk.Button(btn_frm, text="Salir", command=self.destroy).pack(side="left", padx=5)

    def show_date_picker(self):
        # abrir picker en posición relativa al botón
        x = self.winfo_rootx() + self.entry_fecha.winfo_x()
        y = self.winfo_rooty() + self.entry_fecha.winfo_y() + 25
        SimpleDatePicker(self, x, y, self.set_fecha)

    def set_fecha(self, fecha_str):
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, fecha_str)

    def agregar_evento(self):
        fecha = self.entry_fecha.get().strip()
        hora = self.entry_hora.get().strip()
        desc = self.entry_desc.get().strip()
        if not (fecha and hora and desc):
            tk.messagebox.showwarning("Aviso", "Completa todos los campos")
            return
        try:
            # validar hora
            datetime.strptime(hora, "%H:%M")
        except ValueError:
            tk.messagebox.showerror("Error", "La hora no es válida, formato HH:MM")
            return
        self.tree.insert("", "end", values=(fecha, hora, desc))
        # limpiar hora y descripción
        self.entry_hora.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)

    def eliminar_evento(self):
        sel = self.tree.selection()
        if not sel:
            tk.messagebox.showwarning("Aviso", "Selecciona algo para eliminar")
            return
        if tk.messagebox.askyesno("Confirmar", "¿Eliminar evento seleccionado?"):
            for s in sel:
                self.tree.delete(s)

if __name__ == "__main__":
    from datetime import datetime
    import tkinter.messagebox
    app = AgendaApp()
    app.mainloop()

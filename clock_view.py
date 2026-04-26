import tkinter as tk
from tkinter import ttk
import math

# Constantes estéticas
CLOCK_RADIUS = 150
CENTER_X = 200
CENTER_Y = 200
BG_COLOR = "#f4f4f9"

class ClockView:
    def __init__(self, root, controller):
        self.root = root
        self.controller = controller
        self.root.title("Reloj Analógico Profesional - MVC")
        self.root.geometry("450x750") 
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)
        self._build_ui()

    def _build_ui(self):
        # Lienzo del Reloj
        self.canvas = tk.Canvas(self.root, width=400, height=400, bg=BG_COLOR, highlightthickness=0)
        self.canvas.pack(pady=(10, 5))

        # Botón de Accesibilidad (Voz)
        self.btn_speak = tk.Button(self.root, text="🔊 Escuchar la Hora", bg="#673AB7", fg="white",
                                   command=self.controller.speak_current_time, font=("Arial", 11, "bold"),
                                   cursor="hand2", padx=10, pady=5)
        self.btn_speak.pack(pady=(0, 15))

        # Panel de Alarma
        f_alarm = tk.Frame(self.root, bg=BG_COLOR)
        f_alarm.pack(pady=5)
        tk.Label(f_alarm, text="Configurar Alarma:", bg=BG_COLOR, font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=4)
        
        self.hour_var, self.min_var, self.period_var = tk.StringVar(value="12"), tk.StringVar(value="00"), tk.StringVar(value="AM")
        ttk.Combobox(f_alarm, textvariable=self.hour_var, values=[f"{i:02d}" for i in range(1, 13)], width=3, state="readonly").grid(row=1, column=0, padx=2)
        tk.Label(f_alarm, text=":", bg=BG_COLOR).grid(row=1, column=1)
        ttk.Combobox(f_alarm, textvariable=self.min_var, values=[f"{i:02d}" for i in range(60)], width=3, state="readonly").grid(row=1, column=2, padx=2)
        ttk.Combobox(f_alarm, textvariable=self.period_var, values=["AM", "PM"], width=4, state="readonly").grid(row=1, column=3, padx=2)
        tk.Button(f_alarm, text="Activar", bg="#4CAF50", fg="white", command=self.controller.handle_set_alarm).grid(row=1, column=4, padx=5)

        # Controles Modo Libre
        self.check_var = tk.BooleanVar(value=False)
        self.check_btn = tk.Checkbutton(self.root, text="Modo Libre (Separar manecillas)", variable=self.check_var, 
                                        command=self.controller.toggle_mode, bg=BG_COLOR, font=("Arial", 10, "bold"))
        self.check_btn.pack(pady=5)

        self.selector_frame = tk.Frame(self.root, bg=BG_COLOR)
        self.selector_frame.pack()
        self.selected_hand_var = tk.StringVar(value="hour")
        
        self.rb_h = tk.Radiobutton(self.selector_frame, text="Horas", variable=self.selected_hand_var, value="hour", bg=BG_COLOR, state="disabled")
        self.rb_m = tk.Radiobutton(self.selector_frame, text="Minutos", variable=self.selected_hand_var, value="minute", bg=BG_COLOR, state="disabled")
        self.rb_s = tk.Radiobutton(self.selector_frame, text="Segundos", variable=self.selected_hand_var, value="second", bg=BG_COLOR, state="disabled")
        self.rb_h.grid(row=0, column=0, padx=5)
        self.rb_m.grid(row=0, column=1, padx=5)
        self.rb_s.grid(row=0, column=2, padx=5)

        self.btn_start = tk.Button(self.root, text="▶ Empezar desde aquí", command=self.controller.start_custom_time, 
                                   bg="#2196F3", fg="white", font=("Arial", 9, "bold"), state="disabled")
        self.btn_start.pack(pady=5)

        self.status_label = tk.Label(self.root, text="Alarma: Desactivada", bg=BG_COLOR, fg="#555555")
        self.status_label.pack()

        self.btn_reset = tk.Button(self.root, text="↻ Volver a Hora Real", command=self.controller.reset_to_real_time, 
                                   bg="#FF9800", fg="white", font=("Arial", 9, "bold"), state="disabled")
        self.btn_reset.pack(pady=10)


    def set_controls_state(self, state):
        """Activa o desactiva botones del modo libre."""
        self.rb_h.config(state=state)
        self.rb_m.config(state=state)
        self.rb_s.config(state=state)
        self.btn_start.config(state=state)

    def draw_clock_face(self):
        """Dibuja la esfera del reloj con sus 60 rayitas."""
        self.canvas.delete("bg")
        self.canvas.create_oval(CENTER_X-CLOCK_RADIUS, CENTER_Y-CLOCK_RADIUS, CENTER_X+CLOCK_RADIUS, CENTER_Y+CLOCK_RADIUS, width=3, outline="#333333", fill="white", tags="bg")
        
        for i in range(60):
            angle = math.radians(i * 6 - 90)
            if i % 5 == 0: # Rayas de las horas
                x1, y1 = CENTER_X + (CLOCK_RADIUS-15) * math.cos(angle), CENTER_Y + (CLOCK_RADIUS-15) * math.sin(angle)
                x2, y2 = CENTER_X + CLOCK_RADIUS * math.cos(angle), CENTER_Y + CLOCK_RADIUS * math.sin(angle)
                self.canvas.create_line(x1, y1, x2, y2, width=3, fill="#333333", tags="bg")
                # Números de las horas
                nx, ny = CENTER_X + (CLOCK_RADIUS-35) * math.cos(angle), CENTER_Y + (CLOCK_RADIUS-35) * math.sin(angle)
                val = i // 5
                self.canvas.create_text(nx, ny, text=str(val if val!=0 else 12), font=("Arial", 14, "bold"), tags="bg")
            else: # Rayas de los minutos
                x1, y1 = CENTER_X + (CLOCK_RADIUS-8) * math.cos(angle), CENTER_Y + (CLOCK_RADIUS-8) * math.sin(angle)
                x2, y2 = CENTER_X + CLOCK_RADIUS * math.cos(angle), CENTER_Y + CLOCK_RADIUS * math.sin(angle)
                self.canvas.create_line(x1, y1, x2, y2, width=1, fill="#999999", tags="bg")

    def update_hands(self, h_ang, m_ang, s_ang):
        """Actualiza la posición de las manecillas."""
        self.canvas.delete("hands")
        params = [(h_ang, 85, 6, "#333333"), (m_ang, 120, 4, "#555555"), (s_ang, 135, 2, "#E53935")]
        for ang, length, width, color in params:
            rad = math.radians(ang - 90)
            self.canvas.create_line(CENTER_X, CENTER_Y, CENTER_X+length*math.cos(rad), CENTER_Y+length*math.sin(rad), 
                                    width=width, fill=color, capstyle=tk.ROUND, tags="hands")
        self.canvas.create_oval(CENTER_X-6, CENTER_Y-6, CENTER_X+6, CENTER_Y+6, fill="#333333", tags="hands")
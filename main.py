import tkinter as tk
from clock_model import ClockModel
from clock_view import ClockView
from datetime import datetime, timedelta
import threading, subprocess, math, time

# Intentar importar winsound solo si estamos en Windows
try:
    import winsound
except ImportError:
    winsound = None

class ClockController:
    def __init__(self):
        self.root = tk.Tk()
        self.model = ClockModel()
        self.view = ClockView(self.root, self)
        self.view.draw_clock_face()
        # Enlaces de eventos para arrastrar agujas
        self.view.canvas.bind("<B1-Motion>", self.handle_drag)
        self.view.canvas.bind("<ButtonPress-1>", self.handle_drag)
        self.tick()
        self.root.mainloop()

    def handle_set_alarm(self):
        h, m, p = int(self.view.hour_var.get()), int(self.view.min_var.get()), self.view.period_var.get()
        if p == "PM" and h != 12: h += 12
        elif p == "AM" and h == 12: h = 0
        self.model.alarm_time = f"{h:02d}:{m:02d}"
        self.model.is_alarm_active = True
        self.view.status_label.config(text=f"Alarma: {self.view.hour_var.get()}:{self.view.min_var.get()} {p}", fg="green")

    def toggle_mode(self):
        """Habilita controles según el check de Modo Libre."""
        self.model.is_manual_mode = self.view.check_var.get()
        if self.model.is_manual_mode:
            self.view.set_controls_state("normal")
            h, m, s = self.model.get_current_time()
            self.model.manual_h_angle, self.model.manual_m_angle, self.model.manual_s_angle = (h%12)*30 + m*0.5, m*6, s*6
        else:
            self.view.set_controls_state("disabled")

    def speak_current_time(self):
        """Lógica de voz literal adaptada para Windows y Mac."""
        if self.model.is_manual_mode:
            h, m = int((self.model.manual_h_angle%360)//30), int((self.model.manual_m_angle%360)//6)
        else:
            t = self.model.custom_time if self.model.is_custom_time_running else datetime.now()
            h, m = t.hour, t.minute
        
        h_12 = h % 12 if h % 12 != 0 else 12
        txt = f"{'Es la una' if h_12==1 else f'Son las {h_12}'} {'en punto' if m==0 else f'y {m}'}"
        
        def talk():
            try:
                # Intento en Windows (PowerShell)
                subprocess.run(f'powershell -c "(New-Object -ComObject SAPI.SPVoice).Speak(\'{txt}\')"', 
                               shell=True, creationflags=0x08000000, check=True)
            except:
                try:
                    # Intento en Mac (comando say)
                    subprocess.run(['say', txt])
                except:
                    print(f"Audio: {txt} (No se pudo reproducir en este SO)")
        threading.Thread(target=talk, daemon=True).start()

    def handle_drag(self, event):
        if not self.model.is_manual_mode: return
        angle = math.degrees(math.atan2(event.y - 200, event.x - 200)) + 90
        if angle < 0: angle += 360
        sel = self.view.selected_hand_var.get()
        if sel == "hour": self.model.manual_h_angle = angle
        elif sel == "minute": self.model.manual_m_angle = angle
        else: self.model.manual_s_angle = angle
        self.update_display()

    def start_custom_time(self):
        h, m, s = int(self.model.manual_h_angle//30)%12, int(self.model.manual_m_angle//6)%60, int(self.model.manual_s_angle//6)%60
        if datetime.now().hour >= 12: h += 12
        self.model.custom_time = datetime.now().replace(hour=h, minute=m, second=s)
        self.model.is_custom_time_running, self.model.is_manual_mode = True, False
        self.view.check_var.set(False)
        self.view.set_controls_state("disabled")
        self.view.btn_reset.config(state="normal")

    def reset_to_real_time(self):
        self.model.is_custom_time_running = False
        self.model.is_manual_mode = False
        self.view.check_var.set(False)
        self.view.set_controls_state("disabled")
        self.view.btn_reset.config(state="disabled")

    def update_display(self):
        if self.model.is_manual_mode:
            ha, ma, sa = self.model.manual_h_angle, self.model.manual_m_angle, self.model.manual_s_angle
        else:
            t = self.model.custom_time if self.model.is_custom_time_running else datetime.now()
            h, m, s = t.hour, t.minute, t.second
            sa, ma, ha = s*6, m*6 + s*0.1, (h%12)*30 + m*0.5
            
            if self.model.check_alarm_trigger(h, m, s):
                def alarm_sound():
                    end_time = time.time() + 5
                    while time.time() < end_time:
                        if winsound:
                            winsound.Beep(1000, 500)
                        else:
                            print("¡BEEP BEEP!")
                            time.sleep(0.5)
                    self.view.status_label.config(text="Alarma: Desactivada", fg="#555555")
                threading.Thread(target=alarm_sound, daemon=True).start()
                
        self.view.update_hands(ha, ma, sa)

    def tick(self):
        if self.model.is_custom_time_running and not self.model.is_manual_mode:
            self.model.custom_time += timedelta(milliseconds=200)
        self.update_display()
        self.root.after(200, self.tick)

if __name__ == "__main__":
    ClockController()
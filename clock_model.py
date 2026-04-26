from datetime import datetime, timedelta

class ClockModel:
    def __init__(self) -> None:
        self.alarm_time = None
        self.is_alarm_active = False
        
        # Modo Manual / Libre
        self.is_manual_mode = False
        self.manual_h_angle = 0.0
        self.manual_m_angle = 0.0
        self.manual_s_angle = 0.0
        
        # Tiempo Personalizado
        self.is_custom_time_running = False
        self.custom_time = datetime.now()

    def get_current_time(self):
        """Retorna la hora real del sistema."""
        now = datetime.now()
        return now.hour, now.minute, now.second

    def check_alarm_trigger(self, hour, minute, second):
        """Verifica si la hora actual coincide con la alarma configurada."""
        if not self.is_alarm_active or not self.alarm_time:
            return False
        
        current_time_str = f"{hour:02d}:{minute:02d}"
        if current_time_str == self.alarm_time and second == 0:
            self.is_alarm_active = False
            return True
        return False
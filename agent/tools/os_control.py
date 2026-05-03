import pyautogui
import platform
import subprocess

class OSController:
    def click_element(self, x: int, y: int):
        """Moves mouse smoothly and clicks."""
        pyautogui.moveTo(x, y, duration=0.3, tween=pyautogui.easeInOutQuad)
        pyautogui.click()
        return "Clicked successfully."

    def type_text(self, text: str):
        pyautogui.write(text, interval=0.05)
        return "Typed text."

    def press_key(self, key: str):
        pyautogui.press(key)
        return f"Pressed key {key}."

    def open_application(self, app_name: str):
        """OS specific app opening."""
        if platform.system() == "Darwin": # macOS
            subprocess.run(["open", "-a", app_name])
            return f"Opened {app_name} on macOS."
        elif platform.system() == "Windows":
            subprocess.run(["start", app_name], shell=True)
            return f"Opened {app_name} on Windows."
        elif platform.system() == "Linux":
            subprocess.Popen([app_name])
            return f"Opened {app_name} on Linux."
        return "Unsupported OS."

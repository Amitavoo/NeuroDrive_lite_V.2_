import time
from colorama import Fore, Style, init

init(autoreset=True)

def log_event(message: str, level: str = "info"):
    timestamp = time.strftime("%H:%M:%S")
    color = Fore.WHITE
    
    if level == "warning":
        color = Fore.YELLOW
    elif level == "danger" or level == "critical":
        color = Fore.RED
    elif level == "success":
        color = Fore.GREEN
    
    print(f"[{timestamp}] {color}{message}{Style.RESET_ALL}")

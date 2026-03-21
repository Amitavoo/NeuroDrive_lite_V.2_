import win32gui

def list_windows():
    print("Listing all visible windows to find DroidCam...")
    def callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            text = win32gui.GetWindowText(hwnd)
            if text:
                print(f"- {text}")
    win32gui.EnumWindows(callback, None)

list_windows()

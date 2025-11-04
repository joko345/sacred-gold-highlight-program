

import keyboard
import mouse
import threading
import time

# ===== STATUS GLOBAL =====
running = False
stop_event = threading.Event()
pause_event = threading.Event()  # digunakan untuk pause sementara di mode 2
last_sent = 0.0
last_sent_lock = threading.Lock()
current_mode = 1  # default mode = 1
thread_handle = None
last_right_click_time = 0.0


# ===== MODE 1 =====
def auto_alt_mode1(interval=0.05, hold_time=0.03):
    """Mode 1: battle."""
    global last_sent
    while not stop_event.is_set():
        keyboard.press('alt')
        time.sleep(hold_time)
        keyboard.release('alt')
        with last_sent_lock:
            last_sent = time.time()
        time.sleep(interval)


# ===== MODE 2 =====
def auto_alt_mode2(interval=0.12):
    """Mode 2: signName battle."""
    global last_sent, last_right_click_time
    while not stop_event.is_set():
        # Jika pause aktif (karena klik kanan), tunggu
        if pause_event.is_set():
            # cek apakah sudah 5 detik sejak klik kanan terakhir
            if time.time() - last_right_click_time >= 5:
                pause_event.clear()
                print("▶️ Auto-Alt (Mode 2) rerun 5 sec.")
            else:
                time.sleep(0.05)
                continue

        keyboard.press('alt')
        time.sleep(0.01)
        keyboard.release('=')
        with last_sent_lock:
            last_sent = time.time()
        time.sleep(interval)


# ===== TOGGLE ALT ON/OFF =====
def on_alt_press(event):
    """Toggle Auto Alt ON/OFF"""
    global running, stop_event, thread_handle, current_mode
    with last_sent_lock:
        delta = time.time() - last_sent
    if delta < 0.06:
        return

    if not running:
        running = True
        stop_event.clear()
        if current_mode == 1:
            thread_handle = threading.Thread(target=auto_alt_mode1, daemon=True)
            print("[Mode 1] active")
        else:
            thread_handle = threading.Thread(target=auto_alt_mode2, daemon=True)
            print("[Mode 2] active")
        thread_handle.start()
        print("🟢 Auto-Alt ON ")
    else:
        running = False
        stop_event.set()
        print("🔴 Auto-Alt OFF")


# ===== GANTI MODE =====
def switch_mode(new_mode):
    """switch mode by pressing [ or ]"""
    global current_mode, running, stop_event
    if running:
        stop_event.set()
        time.sleep(0.1)
        running = False
        print("🔴 Auto-Alt off by switchig")
    current_mode = new_mode
    print(f"🔁 switch to mode {current_mode}: " +
          ("battle mode" if current_mode == 1 else "highlight mode"))


# ===== EVENT KLIK KANAN =====
def on_right_click(event):
    """Pause mode 2 selama 5 detik setelah klik kanan."""
    global current_mode, pause_event, last_right_click_time
    if current_mode == 2 and running:
        last_right_click_time = time.time()
        if not pause_event.is_set():
            pause_event.set()
            print("⏸️ Auto-Alt (Mode 2)postponed by right click.")


# ===== MAIN PROGRAM =====
def main():
    print("=== Auto-Alt Dual Mode ===")
    print("[ : Mode 1 (battlemode. flickering highlight, able to aim enemies body)")
    print("] : Mode 2 (highlight mode. highlight keep on, on able click foe name to attack)")
    print("Alt : Toggle ON/OFF  ?? switch mode press [ or ]  ??  f10 : exit\n")

    keyboard.on_press_key('alt', on_alt_press, suppress=False)
    keyboard.on_press_key('[', lambda e: switch_mode(1))
    keyboard.on_press_key(']', lambda e: switch_mode(2))
    mouse.on_right_click(on_right_click)

    keyboard.wait('f10')
    if running:
        stop_event.set()
    print("made by https://github.com/joko345")


if __name__ == "__main__":
    main()

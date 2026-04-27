import pygetwindow as gw
import ctypes
import mss
import numpy as np
import cv2
import time

# DPI awareness for high-res displays
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except:
    pass

def get_quest_window(exclude_title):
    all_titles = gw.getAllTitles()
    target_keywords = ["Meta Quest Casting", "Oculus", "Quest Link"]
    
    for title in all_titles:
        if not title.strip() or exclude_title in title:
            continue
        if any(k.lower() in title.lower() for k in target_keywords):
            wins = gw.getWindowsWithTitle(title)
            if not wins: continue
            win = wins[0]
            # Restore if minimized
            if win.top <= -32000:
                win.restore()
                time.sleep(0.5)
                win = gw.getWindowsWithTitle(title)[0]
            if win.width > 100 and win.height > 100:
                return win
    return None

def capture_frame(sct, win):
    if not win: return None
    try:
        region = {"top": win.top, "left": win.left, "width": win.width, "height": win.height}
        img = np.array(sct.grab(region))
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    except:
        return None
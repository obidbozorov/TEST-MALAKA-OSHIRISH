import pyautogui
import pytesseract
import time
from PIL import Image

# --- SOZLAMALAR ---
# Fon va matn rangi orasidagi minimal farq. 
# Agar matn topilmayotgan bo'lsa, bu qiymatni pasaytiring (masalan, 25).
# Agar ortiqcha narsalarni ham matn deb olayotgan bo'lsa, ko'taring (masalan, 60).
COLOR_DIFFERENCE_THRESHOLD = 40
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
# Skanerlashda chetlardan qoldiriladigan bo'sh joy (piksellarda)
PADDING = 15
# ------------------

def color_diff(c1, c2):
    """Ikki rang (RGB) orasidagi farqni hisoblaydi"""
    r1, g1, b1 = c1
    r2, g2, b2 = c2
    return abs(r1 - r2) + abs(g1 - g2) + abs(b1 - b2)

def find_horizontal_bounds(screenshot, y):
    """Berilgan Y koordinata bo'yicha matnning gorizontal chegaralarini topadi"""
    width, height = screenshot.size
    
    # Chap chekkadagi pikselni fon rangi deb qabul qilamiz
    background_color = screenshot.getpixel((0, y))
    
    left_bound = -1
    right_bound = -1

    # Chapdan o'ngga qarab matnning boshlanishini izlash
    for x in range(width):
        pixel_color = screenshot.getpixel((x, y))
        if color_diff(background_color, pixel_color) > COLOR_DIFFERENCE_THRESHOLD:
            left_bound = x
            break
            
    # O'ngdan chapga qarab matnning tugashini izlash
    for x in range(width - 1, -1, -1):
        pixel_color = screenshot.getpixel((x, y))
        if color_diff(background_color, pixel_color) > COLOR_DIFFERENCE_THRESHOLD:
            right_bound = x
            break
            
    return left_bound, right_bound

def run_auto_selector():
    """Asosiy funksiya: foydalanuvchi harakatlari asosida matnni ajratib oladi"""
    try:
        # 1. YUQORI CHEGARANI OLISH
        print("\n[1-QADAM] Iltimos, sichqonchani matn blokining YUQORI qatoriga olib boring.")
        print("Koordinatalar 5 soniyadan so'ng olinadi...")
        time.sleep(5)
        
        mouse_x, top_y = pyautogui.position()
        print(f"Yuqori chegara (Y1) olindi: {top_y}")

        # To'liq ekran rasmini olish
        full_screenshot = pyautogui.screenshot()
        
        # Gorizontal chegaralarni topish
        left_x, right_x = find_horizontal_bounds(full_screenshot, top_y)
        
        if left_x == -1 or right_x == -1:
            print("\nXATOLIK: Yuqori qatorda matn chegaralari topilmadi.")
            print("Sichqoncha to'g'ri matn qatorida turganiga ishonch hosil qiling.")
            return

        print(f"Matnning gorizontal chegaralari avtomatik aniqlandi: X1={left_x}, X2={right_x}")

        # 2. QUYI CHEGARANI OLISH
        print("\n[2-QADAM] Endi sichqonchani matn blokining QUYI qatoriga olib boring.")
        print("Koordinatalar 5 soniyadan so'ng olinadi...")
        time.sleep(5)
        
        _, bottom_y = pyautogui.position()
        print(f"Quyi chegara (Y2) olindi: {bottom_y}")

        # Chegaralarni PADDING hisobiga biroz kengaytirish
        final_left = max(0, left_x - PADDING)
        final_top = max(0, top_y - PADDING)
        final_width = (right_x + PADDING) - final_left
        final_height = (bottom_y + PADDING) - final_top
        
        region_coords = (final_left, final_top, final_width, final_height)
        
        print(f"\nHisoblangan yakuniy maydon: {region_coords}")
        print("Ushbu maydondan matn olinmoqda...")
        
        # Belgilangan maydondan tasvirni olish
        text_area_image = pyautogui.screenshot(region=region_coords)
        
        # OCR yordamida matnni olish
        text = pytesseract.image_to_string(text_area_image, lang='uzb+eng')
        
        print("\n--- Ajratib olingan matn ---\n")
        print(text)

    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")

if __name__ == "__main__":
    # Tesseract dasturining yo'lini ko'rsatish (agar zarur bo'lsa)
    # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    run_auto_selector()
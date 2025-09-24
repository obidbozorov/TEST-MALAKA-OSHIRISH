import pyautogui
import pytesseract
import time

# Windows uchun Tesseract o'rnatilgan joyni ko'rsatish kerak bo'lishi mumkin
# Masalan: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
def get_chrome_text():
    """
    Google Chrome oynasidagi matnni oladi.
    """
    try:
        # Barcha ochiq oynalarni topish
        all_windows = pyautogui.getWindowsWithTitle("Google Chrome")
        
        if not all_windows:
            print("Google Chrome oynasi topilmadi. Iltimos, brauzerni oching.")
            return None

        # Chrome oynasini aktivlashtirish va oldinga chiqarish
        chrome_window = all_windows[0]
        if not chrome_window.isActive:
            chrome_window.activate()
        
        # Oyna to'liq aktivlashishi uchun kichik pauza
        time.sleep(1)

        # Oynaning joylashuvi va o'lchamlarini olish
        left = chrome_window.left
        top = chrome_window.top
        width = chrome_window.width
        height = chrome_window.height

        # Oynaning ekran tasvirini olish
        screenshot = pyautogui.screenshot(region=(left, top, width, height))
        
        # Olingan tasvirni faylga saqlash (ixtiyoriy, tekshirish uchun)
        # screenshot.save("chrome_screenshot.png")

        # OCR yordamida tasvirdan matnni ajratib olish
        # 'lang' parametriga kerakli tillarni ko'rsatishingiz mumkin, masalan 'eng+rus'
        # O'zbek tili uchun 'uzb' yoki 'uzb_cyrl'
        text = pytesseract.image_to_string(screenshot, lang='eng+rus+uzb')
        
        return text

    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")
        return None

if __name__ == "__main__":
    print("Google Chrome oynasidagi matnni olish boshlandi...")
    print("Iltimos, 3 soniya kuting...")
    time.sleep(3) # Kod ishga tushgandan so'ng kerakli oynani ochishga vaqt
    
    extracted_text = get_chrome_text()
    
    if extracted_text:
        print("\n--- Olingan matn ---\n")
        print(extracted_text)
    else:
        print("\nMatnni olishning imkoni bo'lmadi.")
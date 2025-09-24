import pyautogui
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import tkinter as tk
from tkinter import messagebox
import threading
import time
import os

# TESSERACT YO'LINI AVTOMATIK SOZLASH
def setup_tesseract():
    """Tesseract yo'lini avtomatik topish va sozlash"""
    if os.name == 'nt':  # Windows
        username = os.getenv("USERNAME", "")
        possible_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            fr"C:\Users\{username}\AppData\Local\Tesseract-OCR\tesseract.exe",
            r"C:\tesseract\tesseract.exe"
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"✅ Tesseract topildi: {path}")
                return True
        
        print("❌ Tesseract topilmadi!")
        print("💡 Tesseract o'rnatish kerak:")
        print("   1. https://github.com/UB-Mannheim/tesseract/wiki ga o'ting")
        print("   2. 'tesseract-ocr-w64-setup' ni yuklab oling")
        print("   3. O'rnatishda barcha tillarni tanlang")
        print("   4. Ushbu kodni qayta ishga tushiring")
        return False
    
    else:  # Linux/macOS
        try:
            # Terminal'da mavjudligini tekshirish
            result = os.system("tesseract --version > /dev/null 2>&1")
            if result == 0:
                print("✅ Tesseract Linux/macOS da mavjud")
                return True
            else:
                print("❌ Tesseract o'rnatilmagan!")
                print("💡 O'rnatish:")
                print("   Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-uzb")
                print("   macOS: brew install tesseract")
                return False
        except:
            return False

def test_tesseract():
    """Tesseract ishlashini test qilish"""
    try:
        # Oddiy test rasmi yaratish
        img = Image.new('RGB', (200, 50), color='white')
        draw = ImageDraw.Draw(img)
        
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        draw.text((10, 15), "Test 123", fill='black', font=font)
        
        # OCR test
        text = pytesseract.image_to_string(img, lang='eng')
        if "Test" in text or "123" in text:
            print("✅ OCR test muvaffaqiyatli!")
            
            # Mavjud tillarni ko'rsatish
            try:
                langs = pytesseract.get_languages()
                print(f"✅ Mavjud tillar: {', '.join(langs)}")
                if 'uzb' in langs:
                    print("✅ O'zbek tili mavjud!")
                else:
                    print("⚠️  O'zbek tili topilmadi. Ingliz va rus tillaridan foydalaniladi.")
            except:
                print("ℹ️  Til ro'yxatini olishda xatolik")
            
            return True
        else:
            print(f"⚠️  OCR test natijasi: '{text.strip()}'")
            return True
    except Exception as e:
        print(f"❌ OCR test xatoligi: {e}")
        return False

class OCRSelector:
    def __init__(self):
        self.start_x = 0
        self.start_y = 0
        self.end_x = 0
        self.end_y = 0
        self.selecting = False
        self.root = None
        self.canvas = None
        
    def show_instructions(self):
        """Foydalanish ko'rsatmalari"""
        print("=" * 60)
        print("🖱️  SICHQONCHA BILAN SOHA TANLASH VA OCR")
        print("=" * 60)
        print("📋 Ko'rsatmalar:")
        print("1️⃣  'Boshlash' tugmasini bosing")
        print("2️⃣  Ekran screenshoti olinadi")
        print("3️⃣  Sichqoncha chap tugmasini bosib ushlab turing")
        print("4️⃣  Matn o'qimoqchi bo'lgan sohani belgilang")
        print("5️⃣  Sichqonchani qo'yib yuboring")
        print("6️⃣  OCR natijasini ko'ring")
        print("=" * 60)
        
    def take_screenshot_and_select(self):
        """Ekran screenshoti olib, tanlash oynasini ochadi"""
        try:
            # Ekran screenshoti olish
            screenshot = pyautogui.screenshot()
            
            # Tanlash oynasini yaratish
            self.create_selection_window(screenshot)
            
        except Exception as e:
            messagebox.showerror("Xatolik", f"Screenshot olishda xatolik: {e}")
    
    def create_selection_window(self, screenshot):
        """Tanlash uchun to'liq ekran oynasi yaratadi"""
        self.root = tk.Tk()
        self.root.title("Soha tanlang (Chap tugma bilan tortib belgilang)")
        
        # To'liq ekran rejimi
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg='black')
        
        # Canvas yaratish
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        self.canvas = tk.Canvas(
            self.root, 
            width=screen_width, 
            height=screen_height,
            highlightthickness=0,
            bg='black'
        )
        self.canvas.pack()
        
        # Screenshot'ni canvas'ga joylashtirish
        # PIL Image'ni Tkinter format'ga o'tkazish
        from PIL import ImageTk
        self.screenshot_image = screenshot
        self.photo = ImageTk.PhotoImage(screenshot)
        self.canvas.create_image(0, 0, anchor='nw', image=self.photo)
        
        # Yordam matni
        help_text = "Matn o'qimoqchi bo'lgan sohani chap tugma bilan belgilang. ESC - chiqish"
        self.canvas.create_text(
            screen_width // 2, 30,
            text=help_text,
            fill='yellow',
            font=('Arial', 16, 'bold')
        )
        
        # Sichqoncha hodisalari
        self.canvas.bind('<Button-1>', self.on_click)  # Chap tugma bosildi
        self.canvas.bind('<B1-Motion>', self.on_drag)  # Sichqoncha tortilmoqda
        self.canvas.bind('<ButtonRelease-1>', self.on_release)  # Tugma qo'yib yuborildi
        
        # Klaviatura hodisalari
        self.root.bind('<Escape>', self.close_window)
        self.root.bind('<Return>', self.close_window)
        
        # Focus berish
        self.root.focus_force()
        self.canvas.focus_set()
        
        # Selection rectangle yaratish (yashirin)
        self.selection_rect = self.canvas.create_rectangle(0, 0, 0, 0, 
                                                          outline='red', 
                                                          width=3, 
                                                          fill='',
                                                          state='hidden')
        
        self.root.mainloop()
    
    def on_click(self, event):
        """Sichqoncha chap tugma bosilganda"""
        self.selecting = True
        self.start_x = event.x
        self.start_y = event.y
        
        # Rectangle'ni ko'rsatish
        self.canvas.itemconfig(self.selection_rect, state='normal')
        print(f"Tanlash boshlandi: ({self.start_x}, {self.start_y})")
    
    def on_drag(self, event):
        """Sichqoncha tortilayotganda"""
        if self.selecting:
            # Rectangle'ni yangilash
            self.canvas.coords(self.selection_rect, 
                             self.start_x, self.start_y, 
                             event.x, event.y)
            
            # Hozirgi o'lchamlarni ko'rsatish
            width = abs(event.x - self.start_x)
            height = abs(event.y - self.start_y)
            
            # Info text yangilash
            info_text = f"O'lcham: {width} x {height} px"
            if hasattr(self, 'info_text_id'):
                self.canvas.delete(self.info_text_id)
            
            self.info_text_id = self.canvas.create_text(
                event.x + 10, event.y - 20,
                text=info_text,
                fill='lime',
                font=('Arial', 12),
                anchor='nw'
            )
    
    def on_release(self, event):
        """Sichqoncha tugmasi qo'yib yuborilganda"""
        if self.selecting:
            self.selecting = False
            self.end_x = event.x
            self.end_y = event.y
            
            # Koordinatalarni to'g'rilash (min/max)
            x1 = min(self.start_x, self.end_x)
            y1 = min(self.start_y, self.end_y)
            x2 = max(self.start_x, self.end_x)
            y2 = max(self.start_y, self.end_y)
            
            width = x2 - x1
            height = y2 - y1
            
            print(f"Soha tanlandi: ({x1}, {y1}) - ({x2}, {y2})")
            print(f"O'lchamlar: {width} x {height}")
            
            # OCR jarayonini boshlash
            if width > 10 and height > 10:  # Minimum o'lcham tekshirish
                self.root.destroy()
                self.perform_ocr(x1, y1, width, height)
            else:
                messagebox.showwarning("Ogohlantirish", "Soha juda kichik! Qayta urinib ko'ring.")
    
    def close_window(self, event=None):
        """Oynani yopish"""
        if self.root:
            self.root.destroy()
            print("Bekor qilindi.")
    
    def perform_ocr(self, x, y, width, height):
        """Tanlangan sohada OCR bajarish"""
        try:
            print("\n" + "="*50)
            print("🔍 OCR bajarilmoqda...")
            print(f"📐 Soha: x={x}, y={y}, width={width}, height={height}")
            
            # Tanlangan sohani kesib olish
            region_screenshot = self.screenshot_image.crop((x, y, x + width, y + height))
            
            # OCR bajarish
            print("🤖 Matn tanib olinmoqda...")
            
            # Mavjud tillarni tekshirish
            try:
                available_langs = pytesseract.get_languages()
                
                # Til tanlash
                if 'uzb' in available_langs:
                    lang = 'uzb+eng+rus'
                    print("🌐 Tillar: O'zbek + Ingliz + Rus")
                elif 'rus' in available_langs:
                    lang = 'eng+rus' 
                    print("🌐 Tillar: Ingliz + Rus")
                else:
                    lang = 'eng'
                    print("🌐 Til: Ingliz")
                    
            except:
                lang = 'eng'
                print("🌐 Til: Ingliz (default)")
            
            # OCR sozlamalari - standart eng yaxshi
            text = pytesseract.image_to_string(
                region_screenshot, 
                lang=lang,
                config='--oem 3 --psm 6'
            ).strip()
            
            # Natijani ekranga chiqarish
            print("\n" + "="*50)
            print("📝 TOPILGAN MATN:")
            print("="*50)
            
            if text and len(text) >= 5:  # Minimum 5 belgi tekshirish
                print(text)
                
                # Clipboard'ga nusxalash
                try:
                    import pyperclip
                    pyperclip.copy(text)
                    print(f"\n📋 Matn clipboard'ga nusxalandi! ({len(text)} belgi)")
                except ImportError:
                    print(f"\n📝 Matn uzunligi: {len(text)} belgi")
                    print("ℹ️  Clipboard uchun: pip install pyperclip")
                
                # Keyingi soha uchun avtomatik screenshot
                print("\n🔄 Keyingi soha uchun avtomatik tayyorlanmoqda...")
                time.sleep(2)  # 2 soniya kutish
                self.auto_next_screenshot()
                    
            elif text and len(text) < 5:
                print(f"⚠️  Juda qisqa matn topildi: '{text}' ({len(text)} belgi)")
                print("💡 Kamida 5 belgi kerak. Qaytadan urinib ko'ring...")
                
                # Avtomatik keyingi screenshot
                time.sleep(1)
                self.auto_next_screenshot()
                
            else:
                print("❌ Hech qanday matn topilmadi!")
                print("💡 Maslahatlar:")
                print("   - Rasm aniqroq bo'lsin")
                print("   - Shrift o'lchamini kattalashtiring") 
                print("   - Kontrast yaxshiroq bo'lsin")
                print("   - Faqat matn bo'lgan sohani tanlang")
                
                # Avtomatik keyingi screenshot
                time.sleep(2)
                self.auto_next_screenshot()
                
        except Exception as e:
            print(f"❌ OCR xatoligi: {e}")
            print("💡 Tesseract sozlamalarini tekshiring!")
            
            # Xatolikdan keyin ham davom etish
            time.sleep(2)
            self.auto_next_screenshot()
    
    def auto_next_screenshot(self):
        """Keyingi soha uchun avtomatik screenshot"""
        try:
            print("\n" + "="*60)
            print("✅ OCR yakunlandi! Endi boshqa ishlaringiz bilan shug'ullaning.")
            print("🔄 Keyingi OCR uchun:")
            print("   • CTRL + SHIFT + S - yangi screenshot")
            print("   • yoki terminaldagi Enter tugmasini bosing")
            print("   • CTRL + C - dasturni to'xtatish")
            print("="*60)
            
            # Foydalanuvchini kutish
            choice = input("\nKeyingi screenshot uchun Enter bosing (chiqish: 'q'): ").strip().lower()
            
            if choice == 'q':
                print("👋 Dastur to'xtatildi!")
                return
            
            print("📸 Yangi screenshot olinmoqda...")
            time.sleep(1)
            
            # Yangi screenshot olish
            screenshot = pyautogui.screenshot()
            
            # Yangi tanlash oynasini ochish
            self.create_selection_window(screenshot)
            
        except KeyboardInterrupt:
            print("\n👋 Dastur to'xtatildi!")
            return
        except Exception as e:
            print(f"❌ Screenshot xatoligi: {e}")
            print("Dastur to'xtatildi.")

def main():
    """Asosiy funksiya - manual control rejimi"""
    # Tesseract sozlash va test
    print("🔧 Tesseract OCR sozlanmoqda...")
    if not setup_tesseract():
        input("\nTesseract o'rnatib, Enter bosing...")
        return
        
    if not test_tesseract():
        input("\nTesseract sozlamalarini to'g'rilab, Enter bosing...")
        return
    
    selector = OCRSelector()
    
    # Manual control rejimi
    print("\n🚀 MANUAL OCR REJIMI")
    print("="*60)
    print("📋 Qulayliklar:")
    print("• Chap tugma bilan matn sohani belgilang")
    print("• OCR tugagandan keyin boshqa ishlar bilan shug'ullaning")
    print("• Kerakli vaqtda Enter bosib, yangi screenshot oling")
    print("• ESC - selection oynasidan chiqish")
    print("• Terminal'da 'q' + Enter - dasturni to'xtatish")
    print("="*60)
    
    print("\n📸 Birinchi screenshot olinmoqda...")
    input("Tayyor bo'lgach Enter bosing: ")
    
    # Birinchi screenshot va manual loop
    try:
        time.sleep(1)
        selector.take_screenshot_and_select()
    except KeyboardInterrupt:
        print("\n👋 Dastur to'xtatildi (Ctrl+C)!")
    except Exception as e:
        print(f"\n❌ Xatolik: {e}")

# Global hotkey uchun qo'shimcha (ixtiyoriy)
def setup_global_hotkey():
    """Global hotkey sozlash (ixtiyoriy xususiyat)"""
    try:
        import keyboard
        
        def on_hotkey():
            print("\n🔥 CTRL+SHIFT+S bosildi! Screenshot olinmoqda...")
            selector = OCRSelector()
            selector.take_screenshot_and_select()
        
        # CTRL+SHIFT+S hotkey
        keyboard.add_hotkey('ctrl+shift+s', on_hotkey)
        print("🎯 Global hotkey o'rnatildi: CTRL+SHIFT+S")
        
        # Hotkey'ni kuzatish
        keyboard.wait()
        
    except ImportError:
        print("ℹ️  Global hotkey uchun: pip install keyboard")
    except Exception as e:
        print(f"❌ Hotkey xatoligi: {e}")

if __name__ == "__main__":
    # Kerakli kutubxonalar tekshirish
    print("🔍 Kutubxonalar tekshirilmoqda...")
    
    required_packages = ['pyautogui', 'pytesseract', 'pillow']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'pillow':
                import PIL
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Quyidagi kutubxonalar kerak:")
        for pkg in missing_packages:
            print(f"   pip install {pkg}")
        print("\nIltimos avval ularni o'rnating!")
        input("Enter bosing...")
    else:
        print("✅ Barcha kutubxonalar mavjud!")
        main()
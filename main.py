import os
import re
import pyautogui
import pytesseract
import mss
import cv2
import time
import win32api
import win32con
import numpy as np
from PIL import Image


pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

threshold=0.8
energy = 0
difficulty_int = 0

def find_interface(template_path):
   
    while True:
        screenshot = pyautogui.screenshot()
        screenshot = cv2.cvtColor(np.array(screenshot), cv2.COLOR_RGB2BGR)
        template = cv2.imread(template_path, cv2.IMREAD_UNCHANGED)
        result = cv2.matchTemplate(screenshot, template, 
                               cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        x, y = max_loc
        h, w, _ = template.shape
        if float(max_val) >= threshold:
            break

    return x, y, x + w, y + h


def capture_other_info(region):

    screenshot = pyautogui.screenshot(region=region)
    screenshot.save("template_png/fullscreen_memhash.png")  # Зберігаємо для перевірки

    text = pytesseract.image_to_string(screenshot, lang="rus+eng", config="--psm 6 --oem 3")
    return text



def find_and_click_template(monitor, template_file, threshold):
    with mss.mss() as sct:
            # Завантаження шаблону
        template = cv2.imread(template_file, cv2.IMREAD_GRAYSCALE)
        if template is None:
            print(f"Cannot load template: {template_file}")

            # Знімок екрана
        img = np.array(sct.grab(monitor))
        img_gray = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)

            # Пошук шаблону
        result = cv2.matchTemplate(img_gray, template, cv2.TM_CCOEFF_NORMED)
        loc = np.where(result >= threshold)

            # Якщо шаблон знайдено, натискаємо на нього
        for pt in zip(*loc[::-1]):
            x_center = pt[0] + template.shape[1] // 2 + monitor["left"]
            y_center = pt[1] + template.shape[0] // 2 + monitor["top"]
            click_at(x_center, y_center)
            print(f"Clicked on: {x_center}, {y_center} for template {template_file}")
            c_bool_action = True
            time.sleep(1)  # Затримка між натисканнями
            return  # Вихід після успішного кліка
        print("No matching templates found.")


def click_at(x, y):

    """Натискає на вказану точку екрана."""

    try:
        win32api.SetCursorPos((x, y))
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, x, y, 0, 0)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, x, y, 0, 0)
    except Exception as e:
        print(f"Error setting cursor position: {e}")


def capture_and_read(x, y, width, height):
    screenshot = pyautogui.screenshot(region=(x, y, width, height))
    screenshot.save("template_png/temp.png")
    image = Image.open("template_png/temp.png")
    text = pytesseract.image_to_string(image, lang="eng", config="--psm 6 digits")

    numbers = ''.join(filter(str.isdigit, text))
    
    return numbers

if __name__ == "__main__":
    while True:
        try:
            acc_energy = int(input("Write your amount of energy: "))
            if 7500 <= acc_energy <= 9999999999999:
                break
            else:
                print("Please enter a value between 7500 and 9999999999999.")
        except ValueError:
            print("Incorrect format. Please enter a number.")

    bool_mining = False
    monitor = {"top": 0, "left": 0, "width": 1920, "height": 1080}
    
    template_path = "template_png/ident_mh.png"

    while True:
        try:
            coordinates = find_interface(template_path)
            x1, y1, x2, y2 = coordinates
            region = (x1, y1, 375, 575)
            text = capture_other_info(region)
            
            """     Весь текст який бачить tesseract + кривожопський    """
            
            #print(text)       
                                         
            x, y, width, height = x1+240, y1+144, 50, 20
            detected_numbers = capture_and_read(x, y, width, height)
            energy = int(detected_numbers)
         
        except:
            print("I DONT SEE NUMBERS CLOSE YOUR WINDOW!!! pls;)")
            

        if energy >= acc_energy- 200 and bool_mining == False:
            try:
                find_and_click_template(monitor, "template_png/b_mh.png", threshold)
                bool_mining = True
                print("Старт фарму!!!")
            except:
                print("No matching templates found.")
                
        elif None:
            pass #          СКЛАДНІСТЬ ДОБАВИТИ

        elif energy < 2000 and bool_mining == True :
            try:
                find_and_click_template(monitor, "template_png/b_stop_mh.png", threshold)
                bool_mining = False
                print("Стоп фарму!!!")
            except:
                print("No matching templates found.")
        
       

        balance_pattern = re.search(r'Баланс\s*[-:—]?\s*([\d,\.]+)', text)
        difficulty_pattern = re.search(r"Сложность\s*[:—]?\s*(\d+[\.,]?\d*)[Kk]?", text)
        reward_pattern = re.search(r'Награда\s*([\d,]+)', text)
        
        print("Енергія:", energy)
        if balance_pattern:
            print("Баланс:", balance_pattern.group(1))
        else:
            print("Баланс не знайдений")
        if difficulty_pattern:
            try:
                difficulty_value = difficulty_pattern.group(1)
                difficulty_value = difficulty_value.replace('K', '').replace(',', '')
                difficulty_int = int(float(difficulty_value) * 1000)
                print("Складність:", difficulty_int)
            except:
                print("Складність:", difficulty_pattern.group(1))
        else:
            print("Складність:", difficulty_int) 
        if reward_pattern:
            print("Награда:", reward_pattern.group(1))
        else:
            print("Награда не знайдена")
        
        time.sleep(40)
        os.system('cls' if os.name == 'nt' else 'clear')
        
        









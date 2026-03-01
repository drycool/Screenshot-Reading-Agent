import sys
import os
import base64
import subprocess
import tempfile
from PIL import Image, ImageGrab

# Устанавливаем UTF-8 для вывода в консоль Windows
if sys.platform == 'win32':
    os.system("chcp 65001 >nul 2>&1")
    sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

# Проверка версии Pillow
try:
    from PIL import __version__ as pil_version
    major_version = int(pil_version.split('.')[0])
    if major_version < 9:
        print("Ошибка: Требуется Pillow версии 9.0.0 или выше.")
        sys.exit(1)
except ImportError as e:
    print(f"Ошибка Pillow: {e}")
    sys.exit(1)

# Параметры по умолчанию
DEFAULT_PROMPT = "Опишите подробно, что изображено на этом скриншоте."
MODEL = "llava:latest"

def get_clipboard_image():
    """Получает изображение из буфера обмена."""
    try:
        img = ImageGrab.grabclipboard()
        return img
    except Exception as e:
        print(f"Ошибка получения изображения: {e}")
        return None

def open_image_file(file_path):
    """Открывает изображение из файла."""
    try:
        if os.path.exists(file_path):
            return Image.open(file_path)
        else:
            print(f"Ошибка: Файл {file_path} не найден.")
            return None
    except Exception as e:
        print(f"Ошибка открытия файла: {e}")
        return None

def save_temp_image(img):
    """Сохраняет изображение во временный файл."""
    try:
        temp_path = os.path.join(tempfile.gettempdir(), "clipboard_image.png")
        img.save(temp_path, "PNG")
        return temp_path
    except Exception as e:
        print(f"Ошибка сохранения: {e}")
        return None

def send_to_ollama_api(image_path, prompt, model):
    """Отправляет запрос через Ollama API (localhost:11434)."""
    try:
        import urllib.request
        import json
        
        # Кодируем изображение в base64
        with open(image_path, "rb") as f:
            img_base64 = base64.b64encode(f.read()).decode('utf-8')
        
        # Формируем запрос
        payload = {
            "model": model,
            "prompt": prompt,
            "images": [img_base64],
            "stream": False
        }
        
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(
            "http://localhost:11434/api/generate",
            data=data,
            headers={"Content-Type": "application/json"}
        )
        
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get("response", "")
            
    except Exception as e:
        print(f"Ошибка API: {e}")
        return None

def main():
    """Основная функция."""
    try:
        # Аргументы командной строки
        args = sys.argv[1:]
        file_path = None
        prompt = DEFAULT_PROMPT
        
        if len(args) > 0:
            if args[0] == "--file" and len(args) > 1:
                file_path = args[1]
                prompt = " ".join(args[2:]) if len(args) > 2 else DEFAULT_PROMPT
            else:
                prompt = " ".join(args)

        if file_path:
            print(f"[1/4] Открываем файл: {file_path}...")
            img = open_image_file(file_path)
        else:
            print("[1/4] Получаем изображение из буфера обмена...")
            img = get_clipboard_image()
        
        if not img:
            if not file_path:
                print("[ERROR] В буфере обмена нет изображения!")
                print("[HINT] Сделайте скриншот (Win+Shift+S или PrintScreen) или укажите файл через --file <путь>")
            sys.exit(1)
        
        print("[2/4] Подготовка временного файла...")
        temp_path = save_temp_image(img)
        
        if not temp_path:
            print("[ERROR] Не удалось подготовить изображение!")
            sys.exit(1)
        print(f"[OK] Путь: {temp_path}")
        
        print(f"[3/4] Отправляем в Ollama (модель: {MODEL})...")
        
        # Пробуем через API (надёжнее для изображений)
        response = send_to_ollama_api(temp_path, prompt, MODEL)
        
        if response:
            print("\n[4/4] Ответ от Ollama:")
            print("=" * 50)
            print(response)
            print("=" * 50)
        else:
            print("[ERROR] Не удалось получить ответ. Убедитесь, что Ollama запущена.")
        
        print("\n[DONE] Готово!")
        
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()


import os
import uuid
from datetime import date

def upload_to_random(instance, filename: str) -> str:
    # сохраним расширение
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    # 2025/08/21 и т.п.
    ymd = date.today().strftime("%Y/%m/%d")
    # случайное имя
    new_name = f"{uuid.uuid4().hex}{ext}"
    # итоговый относительный путь внутри MEDIA_ROOT
    return f"uploads/{ymd}/{new_name}"

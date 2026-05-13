import sys
import email.message


class MockCGI:
    @staticmethod
    def parse_header(line):
        m = email.message.Message()
        m['content-type'] = line
        return m.get_content_type(), m.get_params() or {}
sys.modules['cgi'] = MockCGI()

import asyncio
import time
import re
from googletrans import Translator, LANGUAGES

def CodeLang(lang: str) -> str:
    lang = lang.lower().strip()
    if lang in LANGUAGES:
        return LANGUAGES[lang].capitalize()
    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code
    return "Error"

def LangDetect(txt: str):
    translator = Translator()
    try:
        res = translator.detect(txt)
        return res.lang, res.confidence
    except:
        return "uk", 1.0

def TransLate(text: str, lang: str) -> str:
    translator = Translator()
    target_code = lang if lang in LANGUAGES else CodeLang(lang)
    try:
        return translator.translate(text, dest=target_code).text
    except:
        return "Помилка перекладу"

async def async_translate_wrapper(text, lang_code):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, TransLate, text, lang_code)

async def async_detect_wrapper(text):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, LangDetect, text)

async def main_process():
    file_name = "text_to_translate.txt"
    target_language = "english" 
    
    try:
        with open(file_name, "r", encoding="utf-8") as f:
            content = f.read()
    except:
        print(f"Помилка: Файл '{file_name}' не знайдено!")
        return

    txt_list = re.split(r'(?<=[.!?]) +', content.strip())

    print(f"Ім'я файлу: {file_name}")
    print(f"Кількість символів: {len(content)}")
    print(f"Кількість речень: {len(txt_list)}")

    start_sync = time.perf_counter()
    orig_code, conf = LangDetect(content)
    
    sync_res = []
    for s in txt_list:
        sync_res.append(TransLate(s, target_language))
    
    sync_time = time.perf_counter() - start_sync

    print(f"Оригінальна мова: {CodeLang(orig_code)}, Код: {orig_code}, Confidence: {conf}")
    print("-" * 30)
    print("ОРИГІНАЛЬНИЙ ТЕКСТ:")
    print(content)
    print("-" * 30)

    target_code = target_language if target_language in LANGUAGES else CodeLang(target_language)
    print(f"Мова перекладу: {CodeLang(target_code)}, Код: {target_code}")
    print("ПЕРЕКЛАД ТЕКСТУ:")
    print(" ".join(sync_res))
    print("-" * 30)

    print("... виконується асинхронний тест часу ...")
    start_async = time.perf_counter()
    
    tasks = [async_translate_wrapper(s, target_code) for s in txt_list]
    tasks.append(async_detect_wrapper(content))
    
    await asyncio.gather(*tasks)
    async_time = time.perf_counter() - start_async

    print(f"Час синхронного визначення та перекладу (3.4.1): {sync_time:.2f} сек")
    print(f"Час асинхронного визначення та перекладу (3.4.2): {async_time:.2f} сек")

if __name__ == "__main__":
    asyncio.run(main_process())

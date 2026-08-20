import os
import asyncio
import time
import deepl
from dotenv import load_dotenv

load_dotenv()

translator = deepl.DeepLClient(
    os.getenv("DEEPL_API_KEY")
)


def translate_sync(text):

    start = time.perf_counter()

    has_korean = any(
        "\uac00" <= char <= "\ud7a3"
        for char in text
    )

    detection_time = time.perf_counter()

    if has_korean:
        target_language = "EN-US"
    else:
        target_language = "KO"

    result = translator.translate_text(
        text,
        target_lang=target_language
    )

    api_time = time.perf_counter()

    print(
        f"Language detection: "
        f"{(detection_time - start) * 1000:.0f} ms"
    )

    print(
        f"Translation API: "
        f"{(api_time - detection_time):.2f} sec"
    )

    print(
        f"Total translation: "
        f"{(api_time - start):.2f} sec"
    )

    return result.text


async def translate_message(text):
    return await asyncio.to_thread(
        translate_sync,
        text
    )
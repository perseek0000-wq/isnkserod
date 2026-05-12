import requests
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

TOKEN = os.environ.get('TOKEN')

# Модели от Hugging Face (бесплатно, качественно, без жёсткой цензуры)
# Использую SDXL — одна из лучших открытых моделей
API_URL = "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
HF_TOKEN = os.environ.get('HF_TOKEN')  # нужно получить бесплатно на huggingface.co

headers = {"Authorization": f"Bearer {HF_TOKEN}"}

async def start(update: Update, context):
    await update.message.reply_text('Отправь описание — нарисую качественно. Без цензуры.')

async def draw(update: Update, context):
    prompt = update.message.text
    await update.message.reply_text(f'🎨 Генерирую: {prompt[:50]}... (до 30 секунд)')

    # Добавляем негативный промпт и усилитель качества
    full_prompt = f"{prompt}, masterpiece, best quality, ultra high res, detailed, 8k"
    negative = "worst quality, low quality, blurry, deformed, ugly"

    payload = {
        "inputs": full_prompt,
        "parameters": {
            "negative_prompt": negative,
            "num_inference_steps": 30,
            "guidance_scale": 7.5
        }
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            with open('img.png', 'wb') as f:
                f.write(response.content)
            await update.message.reply_photo(photo=open('img.png', 'rb'))
        else:
            await update.message.reply_text(f'Ошибка API: {response.status_code}. Напиши /start заново')

    except Exception as e:
        await update.message.reply_text(f'Сбой: {str(e)[:100]}. Попробуй проще запрос')

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, draw))
    print('Бот запущен с SDXL')
    app.run_polling()

if __name__ == '__main__':
    main()
import requests
import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

TOKEN = os.environ.get('TOKEN', 'ВСТАВЬ_ТОКЕН_СЮДА_ВРЕМЕННО')

async def start(update: Update, context):
    await update.message.reply_text('Отправь любое описание — нарисую всё без цензуры.')

async def draw(update: Update, context):
    prompt = update.message.text
    await update.message.reply_text(f'🎨 Рисую: {prompt[:50]}...')

    url = f'https://image.pollinations.ai/prompt/{prompt}'
    response = requests.get(url, timeout=90)

    with open('img.jpg', 'wb') as f:
        f.write(response.content)

    await update.message.reply_photo(photo=open('img.jpg', 'rb'))

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, draw))
    print('Бот запущен')
    app.run_polling()

if __name__ == '__main__':
    main()
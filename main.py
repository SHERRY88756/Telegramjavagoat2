import os
from flask import Flask, request
import telebot
from openai import OpenAI

# 1. Setup Environment Variables
# These will be pulled from your Render Dashboard -> Environment Variables
BOT_TOKEN = os.environ.get('BOT_TOKEN')
HF_TOKEN = os.environ.get('HF_TOKEN')

# 2. Initialize Bot and AI Client
bot = telebot.TeleBot(BOT_TOKEN)
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

app = Flask(__name__)

# --- TELEGRAM BOT LOGIC ---

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Hello! I am your AI assistant powered by DeepSeek. How can I help you today?")

@bot.message_handler(func=lambda message: True)
def chat_with_ai(message):
    try:
        # Show "typing" status in Telegram
        bot.send_chat_action(message.chat.id, 'typing')

        # Call Hugging Face Router
        chat_completion = client.chat.completions.create(
            model="deepseek-ai/DeepSeek-V4-Pro:novita",
            messages=[
                {"role": "user", "content": message.text}
            ],
            max_tokens=500
        )

        # Get the response text
        ai_response = chat_completion.choices[0].message.content
        bot.reply_to(message, ai_response)

    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Sorry, I'm having trouble connecting to the AI right now.")

# --- FLASK SERVER & WEBHOOK SETUP ---

@app.route('/' + BOT_TOKEN, methods=['POST'])
def getMessage():
    json_string = request.get_data().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

@app.route("/")
def webhook():
    bot.remove_webhook()
    # Replace 'YOUR_RENDER_URL' in Render dashboard or set it automatically below
    render_url = os.environ.get('RENDER_EXTERNAL_URL') 
    if render_url:
        bot.set_webhook(url=render_url + '/' + BOT_TOKEN)
        return "Webhook set successfully!", 200
    return "Render URL not found. Please set the Webhook manually or check environment variables.", 400

if __name__ == "__main__":
    # Local testing logic
    app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))

import os
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder
from openai import AsyncOpenAI

# Получаем переменные из окружения
ADMIN_ID = int(os.getenv("ADMIN_ID", "7555904609"))
API_KEY_GPT = os.getenv("API_KEY_GPT")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

client = AsyncOpenAI(
    api_key=API_KEY_GPT, 
    base_url="https://api.proxyapi.ru/openrouter/v1"
)
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

user_data = {}

FREE_MODELS = {
    "xiaomi/mimo-v2-flash:free": "📱 Xiaomi Mimo",
    "mistralai/devstral-2512:free": "💨 Mistral 🔥",
    "openai/gpt-4o-mini": "✨ GPT-4o-mini 🔥",
    "arcee-ai/trinity-mini:free": "⚡ trinity-mini",
    "kwaipilot/kat-coder-pro:free": "💻 kat-coder-pro",
    "meta-llama/llama-3.3-70b-instruct:free": "🦙 Llama-70B 🔥",
    "z-ai/glm-4.5-air:free": "🌀 Glm-4.5-air",
    "qwen/qwen3-4b:free": "🐦 Qwen3-4B",
    "qwen/qwen3-coder:free": "👨‍💻 Qwen3-coder",
    "google/gemma-3-27b-it:free": "💎 Gemma3-27b-it 🔥",
    "deepseek/deepseek-r1-0528:free": "🧠 Deepseek R1",
    "mistralai/mistral-small-3.1-24b-instruct:free": "🌪️ Mistral-small-3.1",
}

def get_main_keyboard():
    """Reply клавиатура для возврата к выбору"""
    builder = ReplyKeyboardBuilder()
    builder.button(text="🔁 Сменить ИИ")
    builder.button(text="ℹ️ Помощь")
    return builder.as_markup(resize_keyboard=True)

def get_version_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="🎁 БЕСПЛАТНАЯ ВЕРСИЯ", callback_data="version_free"))
    builder.row(types.InlineKeyboardButton(text="💎 ПРЕМИУМ ВЕРСИЯ", callback_data="version_premium"))
    return builder.as_markup()

def get_models_keyboard(page=0, per_page=3):
    builder = InlineKeyboardBuilder()
    items = list(FREE_MODELS.items())
    start = page * per_page
    current = items[start:start+per_page]
    
    for model_id, name in current:
        builder.row(types.InlineKeyboardButton(text=name, callback_data=f"setmod_{model_id}"))
    
    pagination = []
    if page > 0:
        pagination.append(types.InlineKeyboardButton(text="◀️", callback_data=f"page_{page-1}"))
    
    total = max(1, (len(items) + per_page - 1) // per_page)
    pagination.append(types.InlineKeyboardButton(text=f"{page+1}/{total}", callback_data="ignore"))
    
    if start + per_page < len(items):
        pagination.append(types.InlineKeyboardButton(text="▶️", callback_data=f"page_{page+1}"))
    
    if pagination:
        builder.row(*pagination)
    
    return builder.as_markup()

@dp.message(F.text == "🔁 Сменить ИИ")
@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    user_data[message.chat.id] = {"history": [], "model": None, "page": 0}
    
    welcome_text = (
        "Добро пожаловать в ИИ Даника!\n\n"
        "Выберите версию бота:\n\n"
        "🎁 БЕСПЛАТНАЯ ВЕРСИЯ\n"
        "• 12+ моделей ИИ без оплаты\n"
        "• GPT-4o, Llama, Mistral и другие\n"
        "• Для большинства задач\n\n"
        "💎 ПРЕМИУМ ВЕРСИЯ\n"
        "• Топовые модели без ограничений\n"
        "• Приоритетная обработка\n"
        "• Эксклюзивные функции"
    )
    
    try:
        msg = await message.answer_photo(
            types.FSInputFile("Danik_img.jpg"),
            caption=welcome_text,
            reply_markup=get_version_keyboard()
        )
    except:
        msg = await message.answer(welcome_text, reply_markup=get_version_keyboard())
    
    # Отправляем reply-клавиатуру без сообщения
    await bot.send_message(
        message.chat.id,
        " ",
        reply_markup=get_main_keyboard()
    )

@dp.message(F.text == "ℹ️ Помощь")
async def help_cmd(message: types.Message):
    await message.answer(
        "🤖 ИИ Даника - помощник\n\n"
        "🔁 Сменить ИИ - выбрать другую модель\n"
        "/start - начать сначала\n\n"
        "Просто отправьте сообщение, чтобы начать диалог!"
    )

@dp.callback_query(F.data == "version_free")
async def free_version(callback: types.CallbackQuery):
    text = (
        "🎁Бесплатная версия активирована!\n\n"
        "🔥Доступно 12+ моделей ИИ:\n\n"
        "✨ GPT-4o-mini — интеллект OpenAI\n"
        "🦙 Llama-70B — мощь от Meta\n"
        "💨 Mistral — скорость и качество\n"
        "💎 Gemma3 — премиум от Google\n\n"
        "Выберите модель ниже:"
    )
    
    if callback.message.photo:
        await callback.message.edit_caption(caption=text, reply_markup=get_models_keyboard())
    else:
        await callback.message.edit_text(text, reply_markup=get_models_keyboard())
    await callback.answer()

@dp.callback_query(F.data == "version_premium")
async def premium_version(callback: types.CallbackQuery):
    await callback.answer("Премиум версия скоро будет доступна!", show_alert=True)

@dp.callback_query(F.data.startswith("page_"))
async def page_change(callback: types.CallbackQuery):
    page = int(callback.data.split("_")[1])
    await callback.message.edit_reply_markup(reply_markup=get_models_keyboard(page))
    await callback.answer()

@dp.callback_query(F.data == "ignore")
async def ignore(callback: types.CallbackQuery):
    await callback.answer()

@dp.callback_query(F.data.startswith("setmod_"))
async def model_choice(callback: types.CallbackQuery):
    model_id = callback.data.split("_", 1)[1]
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    
    user_data[chat_id] = {"history": [], "model": model_id, "page": 0}
    model_name = FREE_MODELS.get(model_id, model_id)
    
    text = (
        f"✨Модель активирована!\n\n"
        f"Вы выбрали: {model_name}\n\n"
        f"Теперь можете отправлять сообщения — я готов помогать!\n"
        f"Для смены модели нажмите «Сменить ИИ»"
    )
    
    if callback.message.photo:
        await callback.message.edit_caption(caption=text)
    else:
        await callback.message.edit_text(text)
    await callback.answer("✅ Модель выбрана!")
    
    # Логирование выбора модели для админа
    try:
        await bot.send_message(
            ADMIN_ID,
            f"📝 Выбор модели\n"
            f"👤 {callback.from_user.full_name} (@{callback.from_user.username})\n"
            f"🆔 {user_id}\n"
            f"🤖 Модель: {model_name}"
        )
    except:
        pass

@dp.message()
async def handle_message(message: types.Message):
    chat_id = message.chat.id
    user_id = message.from_user.id
    
    if chat_id not in user_data or not user_data[chat_id].get("model"):
        await message.answer("Сначала выберите модель ИИ через /start или кнопку «Сменить ИИ»")
        return
    
    state = user_data[chat_id]
    user_msg = message.text[:500]
    
    if "history" not in state:
        state["history"] = []
    state["history"].append({"role": "user", "content": user_msg})
    
    if len(state["history"]) > 5:
        state["history"] = state["history"][-5:]
    
    # Логирование запроса для админа
    try:
        await bot.send_message(
            ADMIN_ID,
            f"📨 Новый запрос\n"
            f"👤 {message.from_user.full_name}\n"
            f"🆔 {user_id}\n"
            f"🤖 Модель: {FREE_MODELS.get(state['model'], state['model'])}\n"
            f"📝 Текст: {user_msg[:100]}..."
        )
    except:
        pass
    
    # Показываем статус "печатает"
    await bot.send_chat_action(chat_id, "typing")
    
    # Отправляем сообщение с анимацией загрузки
    loading_msg = await message.answer("⏳ ИИ генерирует ответ...")
    
    try:
        response = await client.chat.completions.create(
            model=state["model"],
            messages=[{"role": "system", "content": "Ты — полезный и вежливый ИИ-ассистент."}] + state["history"],
            max_tokens=1000,
            temperature=0.7
        )
        
        answer = response.choices[0].message.content
        
        # Удаляем сообщение "загрузка"
        await loading_msg.delete()
        
        # Отправляем ответ частями, если он длинный
        if len(answer) > 4000:
            chunks = [answer[i:i+4000] for i in range(0, len(answer), 4000)]
            for chunk in chunks:
                await message.answer(chunk)
                await asyncio.sleep(0.5)  # Небольшая задержка между частями
        else:
            await message.answer(answer)
        
        state["history"].append({"role": "assistant", "content": answer})
        
    except asyncio.TimeoutError:
        await loading_msg.edit_text("⏳ ИИ долго думает...")
        await asyncio.sleep(2)
        try:
            # Вторая попытка с меньшим количеством токенов
            response = await client.chat.completions.create(
                model=state["model"],
                messages=[{"role": "system", "content": "Ты — полезный и вежливый ИИ-ассистент."}] + state["history"],
                max_tokens=500,
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            await loading_msg.edit_text(answer)
            state["history"].append({"role": "assistant", "content": answer})
            
        except Exception as e:
            await loading_msg.edit_text("Ошибка подключения. Выберите другую модель через «Сменить ИИ»")
            
    except Exception as e:
        await loading_msg.edit_text("Ошибка. Выберите другую модель через «Сменить ИИ»")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Токен бота (замените на ваш)
BOT_TOKEN = "твой токен"

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Состояния для FSM
class SurveyStates(StatesGroup):
    question_1 = State()
    question_2 = State()
    question_3 = State()
    question_4 = State()
    question_5 = State()
    question_6 = State()
    question_7 = State()
    question_8 = State()
    question_9 = State()
    question_10 = State()
    get_name = State()

# Вопросы и варианты ответов (10 вопросов)
SURVEY_QUESTIONS = [
    {
        "text": "Как вы оцениваете качество наших услуг?",
        "options": ["Отлично", "Хорошо", "Удовлетворительно", "Плохо"]
    },
    {
        "text": "Что вам больше всего понравилось?",
        "options": [
            "Скорость обслуживания",
            "Качество продукции",
            "Вежливость персонала",
            "Цены",
            "Удобство расположения"
        ]
    },
    {
        "text": "Будете ли вы рекомендовать нас друзьям?",
        "options": ["Да, обязательно", "Возможно", "Вряд ли", "Нет"]
    },
    {
        "text": "Насколько вы довольны соотношением цена‑качество?",
        "options": ["Очень доволен", "Скорее доволен", "Нейтрален", "Скорее недоволен", "Очень недоволен"]
    },
    {
        "text": "Как часто вы пользуетесь нашими услугами?",
        "options": ["Регулярно (раз в неделю и чаще)", "Раз в месяц", "Раз в несколько месяцев", "Впервые"]
    },
    {
        "text": "Что могло бы улучшить наш сервис?",
        "options": [
            "Расширение ассортимента",
            "Снижение цен",
            "Улучшение сервиса",
            "Больше акций и скидок",
            "Ничего, всё устраивает"
        ]
    },
    {
        "text": "Откуда вы узнали о нас?",
        "options": [
            "От друзей/знакомых",
            "Реклама в соцсетях",
            "Наружная реклама",
            "Поиск в интернете",
            "Другое"
        ]
    },
    {
        "text": "Устраивает ли вас график работы?",
        "options": ["Полностью устраивает", "Частично устраивает", "Не устраивает"]
    },
    {
        "text": "Оцените удобство нашего сайта/приложения:",
        "options": ["Очень удобно", "Удобно", "Нейтрально", "Неудобно", "Очень неудобно"]
    },
    {
        "text": "Какие дополнительные услуги вы бы хотели видеть?",
        "options": [
            "Бесплатная доставка",
            "Программа лояльности",
            "Онлайн‑запись",
            "Консультации специалиста",
            "Ничего не нужно"
        ]
    }
]

# Главная клавиатура
def get_main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.add(types.InlineKeyboardButton(text="Пройти опрос", callback_data="start_survey"))
    return builder.as_markup()

# Клавиатура с вариантами ответов
def get_survey_keyboard(options):
    builder = InlineKeyboardBuilder()
    for i, option in enumerate(options):
        builder.add(types.InlineKeyboardButton(text=option, callback_data=f"answer_{i}"))
    return builder.adjust(1).as_markup()

# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Добро пожаловать! Нажмите кнопку ниже, чтобы пройти наш короткий опрос (10 вопросов):",
        reply_markup=get_main_keyboard()
    )

# Начало опроса
@dp.callback_query(F.data == "start_survey")
async def start_survey(callback: types.CallbackQuery, state: FSMContext):
    await state.set_state(SurveyStates.question_1)
    await callback.message.edit_text(
        text=SURVEY_QUESTIONS[0]["text"],
        reply_markup=get_survey_keyboard(SURVEY_QUESTIONS[0]["options"])
    )
    await callback.answer()

# Обработка ответов на вопросы
@dp.callback_query(F.data.startswith("answer_"))
async def handle_answer(callback: types.CallbackQuery, state: FSMContext):
    current_state = await state.get_state()
    answer_index = int(callback.data.split("_")[1])

    # Сохраняем ответ
    data = await state.get_data()
    answers = data.get("answers", {})

    state_mapping = {
        SurveyStates.question_1: 0,
        SurveyStates.question_2: 1,
        SurveyStates.question_3: 2,
        SurveyStates.question_4: 3,
        SurveyStates.question_5: 4,
        SurveyStates.question_6: 5,
        SurveyStates.question_7: 6,
        SurveyStates.question_8: 7,
        SurveyStates.question_9: 8,
        SurveyStates.question_10: 9
    }

    if current_state in state_mapping:
        question_idx = state_mapping[current_state]
        answers[f"q{question_idx + 1}"] = SURVEY_QUESTIONS[question_idx]["options"][answer_index]
        await state.update_data(answers=answers)  # Сохраняем в состояние

        next_state_idx = question_idx + 1
        if next_state_idx < len(SURVEY_QUESTIONS):
            next_state = list(state_mapping.keys())[next_state_idx]
            await state.set_state(next_state)
            await callback.message.edit_text(
                text=SURVEY_QUESTIONS[next_state_idx]["text"],
                reply_markup=get_survey_keyboard(SURVEY_QUESTIONS[next_state_idx]["options"])
            )
        else:
            await state.set_state(SurveyStates.get_name)
            await callback.message.edit_text("Спасибо за ответы! Как вас зовут?")
    await callback.answer()

# Получение имени пользователя
@dp.message(SurveyStates.get_name)
async def get_user_name(message: types.Message, state: FSMContext):
    user_name = message.text
    data = await state.get_data()
    answers = data.get("answers", {})  # Безопасное получение с дефолтом

    # Формируем результат опроса
    result_text = f"""Результаты опроса от {user_name}:\n"""
    for i, question in enumerate(SURVEY_QUESTIONS, 1):
        answer = answers.get(f"q{i}", "Не ответил")  # Безопасный доступ к ответу
        result_text += f"""{i}. {question['text']}
Ответ: {answer}
"""

    # Отправляем результаты в чат (в реальном проекте сохраняем в БД)
    await message.answer(result_text + "Большое спасибо за участие в опросе!")
    # Сбрасываем состояние
    await state.clear()

# Запуск бота
async def main():
    print("Бот опроса запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
from aiogram import Dispatcher, Bot, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from function.Parser_Litres import s
from function.Parse_Plati import convertation
from config import token
import asyncio
import aiohttp
dp = Dispatcher()
class Bot_Parser(StatesGroup):
    class Books(StatesGroup):
        name = State()
        author = State()
    class Games(StatesGroup):
        start_game_search = State()
        name_game = State()

keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Пропустить', callback_data='continue')]])


@dp.message(Bot_Parser.Games.name_game)
async def name_game(message: Message, state: FSMContext):
    await message.answer('Ищу...')
    try:
        result = await convertation(message.text)
        if result != 0:
            text = ''
            for i in result:
                text += f'\n\nПродавец: {i[0]}\nЦена: {i[1]}\nСсылка на страницу: {i[2]}'
            await message.answer(f'Результат поиска игры {message.text}:{text}')
        else:
            await message.answer('К сожалению, ничего не нашлось')
        await message.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)
        await state.clear()
    except (aiohttp.ClientError, asyncio.TimeoutError):
        await message.answer('Введите запрос снова')


@dp.message(Bot_Parser.Books.name)
async def name(message: Message, state: FSMContext):
    await state.update_data(name = message.text)
    await state.set_state(Bot_Parser.Books.author)
    data = await state.get_data()
    await message.answer(f'Хорошо, ищем книгу: {data['name']}. Кто автор?', reply_markup=keyboard)
@dp.message(Bot_Parser.Books.author, F.text)
@dp.callback_query(Bot_Parser.Books.author, F.data == 'continue')
async def author_search(event: Message | CallbackQuery, state: FSMContext):
    data = await state.get_data()
    if isinstance(event, Message):
        await event.answer('Ищу...')
        result = await s(data['name'], event.text)
    else:
        await event.message.delete()
        await event.answer()
        await event.message.answer('Ищу...')
        result = await s(data['name'], '')
    if result:
        text = ''
        for i in result:
            text += f'Название: {i['Название']}\nЦена: {i['Цена']} RUB\nРейтинг: {i['Рейтинг']}\nАвтор: {i['Автор']}\nСсылка: {i['Ссылка']}\n\n\n'
        if isinstance(event, Message):
            await event.answer(f'Результат:\n\n {text}')
        else:
            await event.message.answer(f'Результат:\n\n {text}')
    else:
        if isinstance(event, Message):
            await event.answer('Ничего не нашлось')
        else:
            await event.message.answer('Ничего не нашлось')
    await state.clear()
    if isinstance(event, Message):
        await event.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)
    else:
        await event.message.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)


@dp.callback_query(F.data.in_(['book', 'game']))
async def category(callback: CallbackQuery, state: FSMContext):
    if callback.data == 'book':
        await state.set_state(Bot_Parser.Books.name)
        await callback.message.edit_text(text='Какую книгу ищем?')
    elif callback.data == 'game':
        await state.set_state(Bot_Parser.Games.name_game)
        await callback.message.edit_text(text='Какую игру ищем?')

main_keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Книга', callback_data='book')], [InlineKeyboardButton(text='Игра', callback_data='game')]])
@dp.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)

async def main():
    bot = Bot(token=token())
    await dp.start_polling(bot)
try:
    print('Бот начал работу')
    asyncio.run(main())
except KeyboardInterrupt:
    print('Бот остановлен')
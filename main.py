from aiogram import Dispatcher, Bot, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from function.Parser_Litres import s
from function.Parse_Plati import convertation
from config import token, secret
from Data_Base import create, insert, delete, get_history, update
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
async def name_game(message: Message, state: FSMContext, session):
    await message.answer('Ищу...')
    answer = await get_history(message.text.lower().strip())
    if answer == 0:
        try:
            result = await convertation(message.text, session)
            if result:
                text = ''
                for i in result:
                    text += f'\n\nПродавец: {i[0]}\nЦена: {i[1]}\nСсылка на страницу: {i[2]}'
                await message.answer(f'Результат поиска игры {message.text}:{text}')
                await insert(text, message.text.lower().strip())
            else:
                await message.answer('К сожалению, ничего не нашлось')
            await message.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)
            await state.clear()
        except (aiohttp.ClientError, asyncio.TimeoutError):
            await message.answer('Введите запрос снова')
    else:
        await message.answer(f'Результат поиска игры {message.text}:{answer}')
        await message.answer('Нажмите кнопку для начала поиска', reply_markup=main_keyboard)
        await state.clear()

@dp.message(Bot_Parser.Books.name)
async def name(message: Message, state: FSMContext):
    await state.update_data(name = message.text)
    await state.set_state(Bot_Parser.Books.author)
    data = await state.get_data()
    await message.answer(f'Хорошо, ищем книгу: {data['name']}. Кто автор?', reply_markup=keyboard)
@dp.message(Bot_Parser.Books.author, F.text)
@dp.callback_query(Bot_Parser.Books.author, F.data == 'continue')
async def author_search(event: Message | CallbackQuery, state: FSMContext, session):
    data = await state.get_data()
    searcher = data['name']
    if isinstance(event, Message):
        searcher += '-' + event.text
    info = await get_history(searcher.lower().strip())
    if info == 0:
        try:
            if isinstance(event, Message):
                await event.answer('Ищу...')
                result = await s(data['name'], event.text, session)
            else:
                await event.message.delete()
                await event.answer()
                await event.message.answer('Ищу...')
                result = await s(data['name'], '', session)
            if result:
                text = ''
                for i in result:
                    text += f'Название: {i['Название']}\nЦена: {i['Цена']} RUB\nРейтинг: {i['Рейтинг']}\nАвтор: {i['Автор']}\nСсылка: {i['Ссылка']}\n\n\n'
                if isinstance(event, Message):
                    await event.answer(f'Результат:\n\n {text}')
                else:
                    await event.message.answer(f'Результат:\n\n {text}')
                await insert(text, searcher.lower().strip())
            else:
                if isinstance(event, Message):
                    await event.answer('Ничего не нашлось')
                else:
                    await event.message.answer('Ничего не нашлось')
        except TimeoutError:
            if isinstance(event, Message):
                await event.answer('Повторите ввод')
            else:
                await event.message.answer('Повторите ввод') 
    else:
        if isinstance(event, Message):
            await event.answer(f'{info}')
        else:
            await event.message.delete()
            await event.message.answer(f'{info}')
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

class Update_BD(StatesGroup):
    request = State()
@dp.callback_query(F.data.in_(['clear', 'update', 'exit']))
async def functions_admin(callback: CallbackQuery, state: FSMContext):
    if callback.from_user.id == secret():
        if callback.data == 'clear':
            await delete()
            await callback.answer('База данных очищена', show_alert=True)
        elif callback.data == 'exit':
            await callback.message.delete()
        else:
            await state.set_state(Update_BD.request)
            await callback.message.answer('Введите запрос')
    else:
        await callback.answer('Кнопку может нажимать только админ', show_alert=True)
@dp.callback_query(F.data.in_(['search_book', 'search_game']))
async def req(callback: CallbackQuery, state: FSMContext, session):
    await callback.message.delete()
    data = await state.get_data()
    txt = data['txt']
    try:
        if callback.data == 'search_game':
            result = await convertation(txt, session)
            if result:
                text = ''
                for i in result:
                    text += f'\n\nПродавец: {i[0]}\nЦена: {i[1]}\nСсылка на страницу: {i[2]}'
                await update(txt, text)
            else:
                await callback.message.answer('Ничего не найдено')
        else:
            if '-' in txt:
                result = await s(txt.split('-')[0], txt.split('-')[-1], session)
            else:
                result = await s(txt, '', session)
            if result:
                text = ''
                for i in result:
                    text += f'Название: {i['Название']}\nЦена: {i['Цена']} RUB\nРейтинг: {i['Рейтинг']}\nАвтор: {i['Автор']}\nСсылка: {i['Ссылка']}\n\n\n'
                await update(txt, text)
            else:
                await callback.message.answer('Ничего не найдено')
    except TimeoutError:
        await callback.message.answer('Повторите запрос')
    finally:
        await state.clear()
        await callback.message.answer(f'Добро пожаловать, {callback.from_user.first_name}', reply_markup=admin_kb)
button = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Книга', callback_data='search_book')], [InlineKeyboardButton(text='Игра', callback_data='search_game')]])
@dp.message(Update_BD.request)
async def request(message: Message, state: FSMContext):
    txt = message.text.lower().strip()
    await state.update_data(txt = txt)
    answer = await get_history(txt)
    if answer == 0:
        await message.answer('По запросу ничего не найден, повторите ввод')
    else:
        await message.answer('Выберете категорию', reply_markup=button)
admin_kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text='Очистка', callback_data='clear')], [InlineKeyboardButton(text='Обновление', callback_data='update')], [InlineKeyboardButton(text='Выход', callback_data='exit')]])
@dp.message(Command('admin'))
async def admin(message: Message):
    if secret() != message.from_user.id:
        await message.answer('Команда недоступна')
    else:
        await message.answer(f'Добро пожаловать, {message.from_user.first_name}', reply_markup=admin_kb)

async def main():
    bot = Bot(token=token())
    timeout = aiohttp.ClientTimeout(total=10)
    await create()
    async with aiohttp.ClientSession(timeout=timeout) as session:
        dp['session'] = session
        await dp.start_polling(bot)
try:
    print('Бот начал работу')
    asyncio.run(main())
except KeyboardInterrupt:
    print('Бот остановлен')

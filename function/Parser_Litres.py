from bs4 import BeautifulSoup
import aiohttp
async def s(user_book: str, author: str, session):
    headers={'User-Agent': 'Mozilla/5.0'}
    dict_books = []
    url = 'https://www.litres.ru/search/?only_high_rated=true&q=' + user_book.lower()
    async with session.get(url, headers=headers) as response:
        raw_t = await response.text()
        soup = BeautifulSoup(raw_t, 'html.parser')
        try:
            qoute = soup.find('div', class_='E9NoZa_grid').find_all('div', class_='oRc1fa_content oRc1fa_content_full oRc1fa_content_subgridCoverBox')
        except AttributeError:
            return None
        name_aut = ''
        for i in qoute:
            name = i.find('div', class_='_2tAUPW_wrapper _2tAUPW_wrapper_full').find('a', class_='ssKZBq_title').text.lower().replace('\n', '')
            if user_book.lower() == name:
                    aut = i.find('a', class_='_3PjTla_row').text.lower()
                    rate = i.find('div', class_='fgEEmW_rating').find('span', class_='sr-only fgEEmW_rating__label').text
                    url_book = i.find('a', class_='oRc1fa_content__link').get('href')
                    price = i.find('div', class_='NoDLra_finalPrice')
                    if price:
                        if author != '':
                            if author.lower() in aut.lower():
                                name_aut = f'{name.lower()}-{aut.lower()}'
                                dict_books.append({'Название': name.title(), 'Рейтинг': rate, 'Цена': float(price.text[:-2].replace(',', '.').replace('\xa0', '').replace(' ', '')), 'Автор': aut.title(), 'Ссылка': 'https://www.litres.ru' + url_book})
                        else:
                            dict_books.append({'Название': name.title(), 'Рейтинг': rate, 'Цена': float(price.text[:-2].replace(',', '.').replace('\xa0', '').replace(' ', '')), 'Автор': aut.title(), 'Ссылка': 'https://www.litres.ru' + url_book})
        dict_books.sort(key=lambda x: x['Цена'])
        if dict_books:
            if name_aut != '':
                return dict_books[:3]
            else:
                return dict_books[:3]
        else:
            return None

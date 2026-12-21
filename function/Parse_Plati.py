from bs4 import BeautifulSoup 
import aiohttp
url = 'https://plati.market/api/suggest.ashx?'
async def search(user_game: str, session, headers):
    params = {'q': user_game, 'lang': 'ru-RU', 'geo': 'RU', 'v': 2}
    async with session.get(url, params=params, headers=headers) as response:
        json = await response.json(content_type=None)
        if json:
            index = float('inf')
            link = ''
            for i in range(len(json)):
                if json[i]['name'].lower().replace(':', '') == user_game.replace(':', '').lower():
                    index = i
                    break
            if index != float('inf'):
                link = json[index]['link']
            else:
                link = json[0]['link']
            new_url = 'https://plati.market/' + link
            async with session.get(new_url, headers=headers) as response:
                raw_text = await response.text()
                soup = BeautifulSoup(raw_text, 'html.parser')
                qoute = soup.find('div', class_='d-flex flex-column gap-2').find_all('div', class_='radio form-check w-100')
                gift_id = None
                for i in qoute:
                    name = i.find('input', class_='radio__input form-check-input id_c_radios').get('data-name')
                    if name == 'Steam Gift':
                        id = i.find('label', class_='radio__label form-check-label w-100 text-wrap').get('for')
                        gift_id = id
                        break
                if gift_id != None:
                    new_url = new_url + '?id_c=' + id.split('-')[-1] + '&sort=price'
                    return new_url
                else:
                    return 0
        else:
            return 0
async def min_price(user_game: str, session, headers):
    result = await search(user_game, session, headers=headers)
    if result != 0:
        list_par = []
        async with session.get(result, headers=headers) as response:
            raw_text = await response.text()
            soup = BeautifulSoup(raw_text, 'html.parser')
            qoute = soup.find('ul', class_='section-list d-flex justify-content-between justify-content-sm-start flex-wrap').find_all('li', class_='section-list__item')
            for i in qoute:
                name = i.find('span', class_='caption-semibold color-text-secondary text-truncate').text.replace('\xa0', '')
                price = i.find('span', class_='title-bold color-text-title').text[:-2].replace('\xa0', '').replace(',', '.')
                url_game = i.find('a').get('href')
                if len(list_par) < 3:
                    list_par.append([name, float(price), 'https://plati.market/' + url_game])
                else:
                    break
        return list_par
    else:
        return 0
async def convertation(user_game: str):
    headers = {"User-Agent": "Mozilla/5.0"}
    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
        result = await min_price(user_game, session, headers=headers)
        if result != 0:
            async with session.get(url = 'https://finance.rambler.ru/calculators/converter/1-RUB-KZT/') as response:
                rt = await response.text()
                try:
                    soup = BeautifulSoup(rt, 'html.parser')
                    qoute = soup.find('div', class_='N_cub_8e').find_all('div', class_='d91LCLX_')
                    for i in qoute:
                        rate = i.find('span', class_='x9LZBMwk').text
                    for i in result:
                        i[1] = f'{i[1]} RUB / {round(i[1] * float(rate), 2)} KZT'
                except AttributeError:
                    pass
            return result
        else:
            return 0
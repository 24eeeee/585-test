import asyncio
import random
import time
from urllib.parse import urlparse, parse_qs

import httpx
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth
import pandas as pd


HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
}
MAX_CONCURRENT_REQUESTS = 4


def parse_wb_catalog(url: str):
    unique_products = dict()
    state = {"max_page": 0}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(**HEADERS)
        page = context.new_page()
        Stealth().apply_stealth_sync(page)

        def handle_response(response):
            if "__internal/u-search" in response.url and "resultset=catalog" in response.url:
                cur_page = parse_qs(urlparse(response.url).query).get("page", ['1'])[0]
                print(f"Перехвачен запрос. Статус: {response.status}, страница: {cur_page}")
                try:
                    state["max_page"] = int(cur_page)
                    data = response.json()
                    if "products" in data:
                        products = data["products"]
                        print(f"  Найдено товаров в ответе: {len(products)}, всего: {data.get('total', '?')}")

                        for item in products:
                            article = item.get("id")
                            reviews = item.get("feedbacks", 0)
                            price = 0
                            if item.get("sizes"):
                                price_info = item["sizes"][0].get("price", {})
                                price_raw = price_info.get("product", 0)
                                price = price_raw / 100

                            unique_products[article] = {
                                "article": article,
                                "price": price,
                                "reviews": reviews
                            }
                except Exception as e:
                    print(f"Ошибка при чтении JSON: {e}")

        page.on("response", handle_response)

        page.goto(url, timeout=60000)
        page.wait_for_timeout(4000)

        while state['max_page'] < 10:
            page.evaluate("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(random.uniform(1.0, 3.0))
            page.evaluate("window.scrollBy(0, -800);")
            time.sleep(random.uniform(2.0, 5.0))

        browser.close()

    return list(unique_products.values())


async def fetch_card_details(client: httpx.AsyncClient, product: dict, semaphore: asyncio.Semaphore) -> dict:
    if product.get('Проба'):
        return product

    id = product['article']
    url = f"https://spb-basket-cdn-04.geobasket.ru/vol{id[:-5]}/part{id[:-3]}/{id}/info/ru/card.json"
    client.headers['Referer'] = f"https://www.wildberries.ru/catalog/{product['article']}/detail.aspx"

    async with semaphore:
        try:
            response = await client.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                options_list = data.get('options', [])
                for opt in options_list:
                    product[opt.get('name')] = opt.get('value')
        except Exception as e:
            print(f"Ошибка при обработке {product['article']}: {e}")

    await asyncio.sleep(random.uniform(1.0, 3.0))
    print(f"Получена карточка товара {product['article']}")
    return product


async def enrich_products(products: list) -> list:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
    headers = HEADERS
    headers['Origin'] = "https://www.wildberries.ru"

    async with httpx.AsyncClient(headers=headers, http2=True) as client:
        tasks = [fetch_card_details(client, product, semaphore) for product in products]

        result = await asyncio.gather(*tasks, return_exceptions=True)

    return result



def parse(catalog_url):
    products = parse_wb_catalog(catalog_url)

    for _ in range(7):
        products = asyncio.run(enrich_products(products))

    df = pd.DataFrame(products)
    df.to_csv("wb_catalog_enriched_data.csv", index=False, encoding='utf-8')
    return df


if __name__ == "__main__":
    parse("https://www.wildberries.ru/catalog/yuvelirnye-ukrasheniya/koltsa")

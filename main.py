from parser import parse
from clear_data import clear_df
from plots import create_schemas


def main(url: str):
    products_df = parse(url)
    products_df = clear_df(products_df)
    create_schemas(products_df)


if __name__ == "__main__":
    url = "https://www.wildberries.ru/catalog/yuvelirnye-ukrasheniya/koltsa"
    main(url)

import pandas as pd


def clear_df(df: pd.DataFrame) -> pd.DataFrame:
    df['Состав ювелирного изделия'] = df['Состав ювелирного изделия'].fillna(df['Состав бижутерии'])

    text_cols = ['Состав ювелирного изделия', 'Проба', 'Вставка', 'Вид кольца', 'Покрытие']
    for col in text_cols:
        df[col] = (df[col]
                   .astype(str)
                   .str.lower()
                   .str.strip()
                   .str.replace(r'\s+', ' ', regex=True)
                   .str.replace('"', '')
                   .str.replace("'", '')
                   )

    material_map = {
        'золото красное': 'красное золото',
        'красный золото': 'красное золото',
        'золото розовое': 'розовое золото',
        'золото желтое': 'желтое золото',
        'золото белое': 'белое золото',
        'белый золото': 'белое золото',
        'серебро; родий': 'серебро',
        'серебро; позолота': 'серебро позолоченное',
        'серебро 925': 'серебро',
        'серебро; фианит': 'серебро',
        'серебро; золото красное': 'серебро',
        'серебро позолоченное': 'серебро',
        'серебро 925 пробы 100%': 'серебро',
        'серебро 925 пробы': 'серебро'
    }
    df['Состав ювелирного изделия'] = df['Состав ювелирного изделия'].replace(material_map)
    df['Состав ювелирного изделия'] = df['Состав ювелирного изделия'].str.split(';').str[0].str.strip()

    insert_map = {
        'без вставок': 'без вставки',
        'без камней': 'без вставки',
        'нет': 'без вставки',
    }
    df['Вставка'] = df['Вставка'].replace(insert_map)
    df['Вставка'] = df['Вставка'].str.split(';').str[0].str.split(',').str[0].str.strip()
    df['Вставка'] = df['Вставка'].fillna('без вставки')

    df['Вид кольца'] = df['Вид кольца'].str.split(';').str[0].str.strip()
    ring_map = {
        'без классификации': 'классическое',
        'кольцо с фианитами': 'с камнем',
        'кольцо женское золотое': 'классическое',
    }
    df['Вид кольца'] = df['Вид кольца'].replace(ring_map)

    df['Минимальный вес (г)'] = df['Минимальный вес (г)'].astype(str).str.extract(r'([\d\.]+)')[0]
    df['Минимальный вес (г)'] = pd.to_numeric(df['Минимальный вес (г)'], errors='coerce')

    df['Проба'] = df['Проба'].str.split(';').str[0].str.strip()
    df['Проба'] = df['Проба'].str.extract(r'(\d{3})')

    df['Цена за грамм'] = round(df['price'] / df['Минимальный вес (г)'], 2)

    df = df.dropna(axis='columns', thresh=500)
    df = df.dropna(axis='rows', subset=['Проба', 'Минимальный вес (г)', 'Состав ювелирного изделия'])

    df = df.rename(columns={'article': 'Артикул'})
    df = df.rename(columns={'price': 'Цена изделия'})
    df = df.rename(columns={'reviews': 'Количество отзывов'})
    df = df.rename(columns={'Состав ювелирного изделия': 'Материал'})
    df = df.rename(columns={'Минимальный вес (г)': 'Вес'})
    df = df.rename(columns={'Проба': 'Проба металла'})


    df = df.drop(columns=['Вставка', 'Покрытие', 'Вставка', 'Состав комплекта', 'Комплектация', 'Страна производства', 'Цвет'])

    df.to_csv("results/data/wb_catalog_cleared_data.csv", index=False, encoding='utf-8')
    return df


if __name__ == "__main__":
    df = pd.read_csv("results/data/wb_catalog_enriched_data.csv")
    df = clear_df(df)
    df.to_csv("results/data/wb_catalog_cleared_data.csv", index=False, encoding='utf-8')

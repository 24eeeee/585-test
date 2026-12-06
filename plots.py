import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


def create_schemas(df: pd.DataFrame):
    sns.set_theme(style="whitegrid")

    # --- БАЗОВЫЙ АНАЛИЗ (ТЗ п.3) ---
    print("=== БАЗОВАЯ СТАТИСТИКА ===")
    print(f"Средняя цена кольца: {df['Цена изделия'].mean():.2f} руб.")
    print(f"Медианная цена кольца: {df['Цена изделия'].median():.2f} руб.")
    print(f"Средняя цена за грамм: {df['Цена за грамм'].mean():.2f} руб.")

    # Выбросы (по методу IQR)
    def find_outliers(group):
        Q1 = group['Цена за грамм'].quantile(0.25)
        Q3 = group['Цена за грамм'].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        mean = group['Цена за грамм'].mean()
        group['Отличие от средней цены за грамм (в пробе)'] = round(group['Цена за грамм'] - mean, 2)
        return group[(group['Цена за грамм'] < lower) | (group['Цена за грамм'] > upper)]

    for purity, group in df.groupby('Проба металла', group_keys=False):
        group_outliers = find_outliers(group)
        print(f"\nДля пробы {purity}:")
        print(f"Найдено выбросов по цене за грамм: {len(group_outliers)}")
        if len(group_outliers) > 0:
            print(group_outliers[['Артикул', 'Цена за грамм', 'Отличие от средней цены за грамм (в пробе)']].head())

    # Топ-10 по отзывам
    top_10 = df.nlargest(10, 'Количество отзывов')
    print("\nТоп-10 товаров по отзывам:")
    print(top_10[['Артикул', 'Количество отзывов', 'Цена изделия']].head(10))

    # --- ВИЗУАЛИЗАЦИЯ (ТЗ п.4) ---

    # 1. Гистограмма цен
    plt.figure(figsize=(10, 6))
    sns.histplot(df['Цена изделия'], bins=40, kde=True, color='gold')
    plt.title('Распределение цен на кольца')
    plt.xlabel('Цена (руб)')
    plt.ylabel('Количество')
    plt.savefig('results/plots/1_price_distribution.png', bbox_inches='tight')
    plt.close()

    # 2. Распределение по пробам
    plt.figure(figsize=(8, 5))
    df['Проба металла'].value_counts().plot(kind='bar', color='silver')
    plt.title('Распределение по пробам металла')
    plt.xlabel('Проба')
    plt.ylabel('Количество товаров')
    plt.savefig('results/plots/2_purity_distribution.png', bbox_inches='tight')
    plt.close()

    # 3. Топ видов колец (аналог "плетения")
    plt.figure(figsize=(10, 6))
    top_types = df['Вид кольца'].value_counts().head(10)
    sns.barplot(x=top_types.values, y=top_types.index, hue=top_types.index, palette='viridis', legend=False)
    plt.title('Топ-10 видов колец')
    plt.xlabel('Количество')
    plt.ylabel('Вид')
    plt.savefig('results/plots/3_top_weaves.png', bbox_inches='tight')
    plt.close()

    # 4. Топ-10 по отзывам
    top_10['label'] = top_10['Артикул'].astype(str) + ' (арт.)'
    plt.figure(figsize=(12, 6))
    sns.barplot(data=top_10, x='Количество отзывов', y='label', hue='Артикул', palette='Blues_d', legend=False)
    plt.title('Топ-10 изделий по количеству отзывов')
    plt.xlabel('Количество отзывов')
    plt.ylabel('Артикул')
    plt.savefig('results/plots/4_top_reviews.png', bbox_inches='tight')
    plt.close()

    # 5. Выбросы по цене за грамм (Boxplot)
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Проба металла', y='Цена за грамм', data=df)
    plt.title('Распределение цены за грамм в разрезе проб')
    plt.xlabel('Проба')
    plt.ylabel('Цена за грамм (руб)')
    plt.savefig('results/plots/5_price_per_gram_outliers.png', bbox_inches='tight')
    plt.close()

    print("\nВсе графики успешно сохранены в results/plots")


if __name__ == "__main__":
    df = pd.read_csv("results/data/wb_catalog_cleared_data.csv")
    create_schemas(df)

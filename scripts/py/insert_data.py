import pandas as pd
import psycopg2
import logging

# Настройка логов
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler("load_data.log"),
        logging.StreamHandler()
    ]
)

tsv_path = "datasets/data.tsv"

try:    
    df = pd.read_csv(tsv_path, sep='\t', header=None, engine='python', names=['query', 'datetime', 'platform'])
    logging.info(f"Файл {tsv_path} успешно загружен, строк: {len(df)}")
    
    # изменяем время на классическое
    df['datetime'] = pd.to_datetime(df['datetime'], unit='s')    
    
    # Мои параметры для подключения к ДБ
    conn = psycopg2.connect(
        dbname="yandex_test",
        user="postgres",
        password="admin",
        host="localhost",
        port=5432
    )
    cur = conn.cursor()
    logging.info("Подключение к PostgreSQL успешно")   

    # делаем вставку в таблицу
    insert_sql = "INSERT INTO image_queries (query, platform, datetime) VALUES (%s, %s, %s)"
    for index, row in df.iterrows():
        cur.execute(insert_sql, (row['query'], row['platform'], row['datetime']))
    conn.commit()
    logging.info(f"Данные успешно вставлены, строк: {len(df)}")

except FileNotFoundError:
    logging.error(f"Файл {tsv_path} не найден")

except psycopg2.Error as e:
    logging.error(f"Ошибка PostgreSQL: {e}")

except Exception as e:
    logging.error(f"Произошла ошибка: {e}")

finally:
    try:
        cur.close()
        conn.close()
        logging.info("Соединение с PostgreSQL закрыто")
    except:
        pass
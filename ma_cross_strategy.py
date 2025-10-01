import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
import numpy as np

# Подключение к БД
PG_HOST = "localhost"
PG_PORT = "5432"
PG_DB = "nzd1"
PG_USER = "postgres"
PG_PASSWORD = "1234"
PG_SCHEMA = "public"
PG_TABLE = "nzd1"

engine = create_engine(f"postgresql+psycopg2://{PG_USER}:{PG_PASSWORD}@{PG_HOST}:{PG_PORT}/{PG_DB}")

# Загружаем данные
df = pd.read_sql(f'SELECT * FROM {PG_SCHEMA}.{PG_TABLE};', engine)

# Дата + время
df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
df.sort_values('Datetime', inplace=True)

# Диапазон дат (можно изменить)
start_date = '2020-01-01'
end_date = '2024-12-31'
df = df[(df['Datetime'] >= start_date) & (df['Datetime'] <= end_date)]

# Скользящие средние
df['MA20'] = df['Close'].rolling(window=20).mean()
df['MA50'] = df['Close'].rolling(window=50).mean()

# Сигналы: 1 - покупка, -1 - продажа
df['Signal'] = 0
df.loc[df['MA20'] > df['MA50'], 'Signal'] = 1
df.loc[df['MA20'] < df['MA50'], 'Signal'] = -1

# Точки изменения сигнала (кросс)
df['PositionChange'] = df['Signal'].diff()

# График
plt.figure(figsize=(14,7))
plt.plot(df['Datetime'], df['Close'], label='NZDUSD Close', color='gray', alpha=0.6)
plt.plot(df['Datetime'], df['MA20'], label='MA20', color='blue')
plt.plot(df['Datetime'], df['MA50'], label='MA50', color='red')

# Покупки (пересечение снизу вверх)
buy_signals = df[df['PositionChange'] == 2]
plt.scatter(buy_signals['Datetime'], buy_signals['Close'], marker='^', color='green', label='Buy Signal', s=100)

# Продажи (пересечение сверху вниз)
sell_signals = df[df['PositionChange'] == -2]
plt.scatter(sell_signals['Datetime'], sell_signals['Close'], marker='v', color='red', label='Sell Signal', s=100)

plt.title('MA Cross Strategy (MA20 vs MA50) on NZDUSD')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
plt.grid(True)
plt.show()

# Выводим результаты сигналов
print("Сигналы покупок:")
print(buy_signals[['Datetime', 'Close']].head())
print("Сигналы продаж:")
print(sell_signals[['Datetime', 'Close']].head())


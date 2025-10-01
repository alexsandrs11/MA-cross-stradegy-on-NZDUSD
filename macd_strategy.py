import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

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

df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
df.sort_values('Datetime', inplace=True)

# Диапазон дат (можно изменить)
start_date = '2020-01-01'
end_date = '2024-12-31'
df = df[(df['Datetime'] >= start_date) & (df['Datetime'] <= end_date)]

# MACD (12,26,9)
ema12 = df['Close'].ewm(span=12, adjust=False).mean()
ema26 = df['Close'].ewm(span=26, adjust=False).mean()
df['MACD'] = ema12 - ema26
df['SignalLine'] = df['MACD'].ewm(span=9, adjust=False).mean()
df['Hist'] = df['MACD'] - df['SignalLine']

# Сигналы (кроссы MACD и сигнальной линии)
df['Signal'] = 0
df.loc[df['MACD'] > df['SignalLine'], 'Signal'] = 1
df.loc[df['MACD'] < df['SignalLine'], 'Signal'] = -1
df['Change'] = df['Signal'].diff()

# График цены + сигналы
plt.figure(figsize=(14,6))
plt.plot(df['Datetime'], df['Close'], label='NZDUSD Close', color='gray')
plt.scatter(df.loc[df['Change']==2, 'Datetime'], df.loc[df['Change']==2, 'Close'],
            marker='^', color='green', label='Buy Signal', s=100)
plt.scatter(df.loc[df['Change']==-2, 'Datetime'], df.loc[df['Change']==-2, 'Close'],
            marker='v', color='red', label='Sell Signal', s=100)
plt.title('NZDUSD Price with MACD Signals')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
plt.grid(True)
plt.show()

# График MACD
plt.figure(figsize=(14,4))
plt.plot(df['Datetime'], df['MACD'], label='MACD', color='blue')
plt.plot(df['Datetime'], df['SignalLine'], label='Signal', color='red')
plt.bar(df['Datetime'], df['Hist'], label='Histogram', color='gray')
plt.title('MACD Indicator')
plt.xlabel('Date')
plt.legend()
plt.grid(True)
plt.show()

# Оценка отработки: цена через 3 свечи
df['Close_after3'] = df['Close'].shift(-3)
buy_perf = (df.loc[df['Change']==2, 'Close_after3'] - df.loc[df['Change']==2, 'Close'])/df.loc[df['Change']==2, 'Close']
sell_perf = (df.loc[df['Change']==-2, 'Close'] - df.loc[df['Change']==-2, 'Close_after3'])/df.loc[df['Change']==-2, 'Close']

print("Средний результат покупки через 3 свечи после сигнала MACD:", buy_perf.mean())
print("Средний результат продажи через 3 свечи после сигнала MACD:", sell_perf.mean())


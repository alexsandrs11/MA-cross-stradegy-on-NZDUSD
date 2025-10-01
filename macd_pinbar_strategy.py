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

# Диапазон дат (можно изменить)
start_date = '2020-01-01'
end_date = '2024-12-31'

# Загружаем данные
df = pd.read_sql(f'SELECT * FROM {PG_SCHEMA}.{PG_TABLE};', engine)
df['Datetime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'])
df.sort_values('Datetime', inplace=True)

# Фильтрация по датам
df = df[(df['Datetime'] >= start_date) & (df['Datetime'] <= end_date)]

# === MACD (12,26,9) ===
ema12 = df['Close'].ewm(span=12, adjust=False).mean()
ema26 = df['Close'].ewm(span=26, adjust=False).mean()
df['MACD'] = ema12 - ema26
df['SignalLine'] = df['MACD'].ewm(span=9, adjust=False).mean()

# === Pin Bar ===
body = abs(df['Close'] - df['Open'])
upper_wick = df['High'] - df[['Close','Open']].max(axis=1)
lower_wick = df[['Close','Open']].min(axis=1) - df['Low']

df['BullPin'] = (lower_wick > 2*body) & (upper_wick < body)
df['BearPin'] = (upper_wick > 2*body) & (lower_wick < body)

# === Комбинированные сигналы ===
# Бычий Pin Bar + MACD выше сигнальной
df['ComboBuy'] = (df['BullPin']) & (df['MACD'] > df['SignalLine'])
# Медвежий Pin Bar + MACD ниже сигнальной
df['ComboSell'] = (df['BearPin']) & (df['MACD'] < df['SignalLine'])

# График
plt.figure(figsize=(14,7))
plt.plot(df['Datetime'], df['Close'], label='NZDUSD Close', color='gray')

plt.scatter(df.loc[df['ComboBuy'], 'Datetime'], df.loc[df['ComboBuy'], 'Close'],
            marker='^', color='green', s=120, label='PinBar+MACD Buy')
plt.scatter(df.loc[df['ComboSell'], 'Datetime'], df.loc[df['ComboSell'], 'Close'],
            marker='v', color='red', s=120, label='PinBar+MACD Sell')

plt.title('Pin Bar + MACD Strategy on NZDUSD')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
plt.grid(True)
plt.show()

# Оценка отработки (через 3 свечи)
df['Close_after3'] = df['Close'].shift(-3)
buy_perf = (df.loc[df['ComboBuy'], 'Close_after3'] - df.loc[df['ComboBuy'], 'Close'])/df.loc[df['ComboBuy'], 'Close']
sell_perf = (df.loc[df['ComboSell'], 'Close'] - df.loc[df['ComboSell'], 'Close_after3'])/df.loc[df['ComboSell'], 'Close']

print("Средний результат BUY (PinBar+MACD) через 3 свечи:", buy_perf.mean())
print("Средний результат SELL (PinBar+MACD) через 3 свечи:", sell_perf.mean())


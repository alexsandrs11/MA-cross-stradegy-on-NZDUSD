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

# Pin bar (условия)
body = abs(df['Close'] - df['Open'])
upper_wick = df['High'] - df[['Close','Open']].max(axis=1)
lower_wick = df[['Close','Open']].min(axis=1) - df['Low']

# Pin bar бычий (длинная нижняя тень)
df['BullPin'] = (lower_wick > 2*body) & (upper_wick < body)
# Pin bar медвежий (длинная верхняя тень)
df['BearPin'] = (upper_wick > 2*body) & (lower_wick < body)

# График
plt.figure(figsize=(14,7))
plt.plot(df['Datetime'], df['Close'], label='NZDUSD Close', color='gray', alpha=0.6)

# Метки бычьих pin bar
plt.scatter(df.loc[df['BullPin'], 'Datetime'],
            df.loc[df['BullPin'], 'Close'],
            marker='^', color='green', s=100, label='Bull Pin Bar')

# Метки медвежьих pin bar
plt.scatter(df.loc[df['BearPin'], 'Datetime'],
            df.loc[df['BearPin'], 'Close'],
            marker='v', color='red', s=100, label='Bear Pin Bar')

plt.title('Pin Bar Patterns on NZDUSD')
plt.xlabel('Date')
plt.ylabel('Price')
plt.legend()
plt.grid(True)
plt.show()

# Оценка отработки (например, через 3 свечи)
df['Close_after3'] = df['Close'].shift(-3)
bull_perf = (df.loc[df['BullPin'], 'Close_after3'] - df.loc[df['BullPin'], 'Close'])/df.loc[df['BullPin'], 'Close']
bear_perf = (df.loc[df['BearPin'], 'Close'] - df.loc[df['BearPin'], 'Close_after3'])/df.loc[df['BearPin'], 'Close']

print("Средний результат бычьих pin bar через 3 свечи:", bull_perf.mean())
print("Средний результат медвежьих pin bar через 3 свечи:", bear_perf.mean())

from src.live_data_manager import get_usa_cpi_live_smart

df, src = get_usa_cpi_live_smart()

print("Source:", src)
print(df.head())

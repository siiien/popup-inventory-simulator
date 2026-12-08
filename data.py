"""Fixed data used by the simulation

- Product names and prices: based on the brand's public information
- Base daily demand (base_demand) and initial warehouse stock: fictional data for the game
- Factors: defined as Decimal strings from the start to avoid rounding errors
"""

from decimal import Decimal

# Maximum capacity of the pop-up store
POPUP_CAPACITY = 1000

# Size of all products
SIZE = "Free"

# Weather demand factors: general clothing (P01, P02, P04, P05)
GENERAL_WEATHER_FACTORS = {
    "Sunny": Decimal("1.00"),
    "Cloudy": Decimal("0.83"),
    "Rainy": Decimal("0.58"),
}

# Weather demand factors: cap (P03)
CAP_WEATHER_FACTORS = {
    "Sunny": Decimal("1.00"),
    "Cloudy": Decimal("0.60"),
    "Rainy": Decimal("0.30"),
}

# Weather demand factors: UV umbrella (P06). Assumes demand on sunny days as a parasol
UMBRELLA_WEATHER_FACTORS = {
    "Sunny": Decimal("0.70"),
    "Cloudy": Decimal("0.50"),
    "Rainy": Decimal("1.00"),
}

# Temperature bands (by daily high). Uses the five bands for late October
# from an outfit-by-temperature guide (World Cleaning, "Outfits by Temperature")
TEMPERATURE_BANDS = ["20~22°C", "17~19°C", "12~16°C", "9~11°C", "5~8°C"]


def _temperature_factors(*values):
    """Returns a {band: Decimal} dict from factor strings given in TEMPERATURE_BANDS order"""
    return {band: Decimal(value) for band, value in zip(TEMPERATURE_BANDS, values)}


# Temperature demand factors (20~22°C, 17~19°C, 12~16°C, 9~11°C, 5~8°C)
HOODIE_TEMPERATURE_FACTORS = _temperature_factors("0.50", "1.00", "1.00", "0.70", "0.40")
TEE_TEMPERATURE_FACTORS = _temperature_factors("1.00", "0.60", "0.30", "0.15", "0.10")
CAP_TEMPERATURE_FACTORS = _temperature_factors("1.00", "1.00", "1.00", "0.90", "0.80")
HOOD_JACKET_TEMPERATURE_FACTORS = _temperature_factors("0.40", "0.80", "1.00", "1.00", "0.60")
FUR_JACKET_TEMPERATURE_FACTORS = _temperature_factors("0.10", "0.20", "0.50", "0.80", "1.00")
UMBRELLA_TEMPERATURE_FACTORS = _temperature_factors("1.00", "1.00", "1.00", "1.00", "1.00")

# (product ID, name, price, base daily demand, initial warehouse stock, weather factors, temperature factors, image path)
# Base daily demand: raised to 1.4x the original values when the temperature factors were added
# Images: saved manually from the brand's product pages into the images folder
PRODUCT_DATA = [
    ("P01", "G COMFORT HOODIE (BLACK)", 62000, 98, 300,
     GENERAL_WEATHER_FACTORS, HOODIE_TEMPERATURE_FACTORS, "images/P01.png"),
    ("P02", "G BABY TEE (COTTON CANDY)", 42000, 140, 400,
     GENERAL_WEATHER_FACTORS, TEE_TEMPERATURE_FACTORS, "images/P02.png"),
    ("P03", "G PATCH CAP (WHITE NAVY)", 68000, 112, 300,
     CAP_WEATHER_FACTORS, CAP_TEMPERATURE_FACTORS, "images/P03.png"),
    ("P04", "G PACKABLE HOOD JACKET (IVORY)", 198000, 63, 200,
     GENERAL_WEATHER_FACTORS, HOOD_JACKET_TEMPERATURE_FACTORS, "images/P04.png"),
    ("P05", "G MIX FUR JACKET (BROWN)", 358000, 28, 100,
     GENERAL_WEATHER_FACTORS, FUR_JACKET_TEMPERATURE_FACTORS, "images/P05.png"),
    ("P06", "GLOWNY X MY MELODY MINI BOW UV UMBRELLA (NAVY)", 58000, 168, 400,
     UMBRELLA_WEATHER_FACTORS, UMBRELLA_TEMPERATURE_FACTORS, "images/P06.png"),
]

# 7-day schedule (Friday to Thursday). Unchanged on restart
WEEKDAY_SCHEDULE = ["Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"]
WEATHER_SCHEDULE = ["Cloudy", "Sunny", "Rainy", "Sunny", "Cloudy", "Rainy", "Sunny"]

# 7-day temperature schedule: (daily high °C, temperature band)
TEMPERATURE_SCHEDULE = [
    (16, "12~16°C"),  # Fri
    (21, "20~22°C"),  # Sat
    (15, "12~16°C"),  # Sun
    (8, "5~8°C"),     # Mon
    (10, "9~11°C"),   # Tue
    (13, "12~16°C"),  # Wed
    (18, "17~19°C"),  # Thu
]

# Weekday demand factors: weekdays (Mon~Fri) 0.67, weekend (Sat, Sun) 1.00
WEEKDAY_FACTORS = {
    "Mon": Decimal("0.67"),
    "Tue": Decimal("0.67"),
    "Wed": Decimal("0.67"),
    "Thu": Decimal("0.67"),
    "Fri": Decimal("0.67"),
    "Sat": Decimal("1.00"),
    "Sun": Decimal("1.00"),
}

# Display rank factors: [rank 1, rank 2, rank 3, other products]
DISPLAY_FACTORS = [
    Decimal("1.00"),
    Decimal("0.80"),
    Decimal("0.60"),
    Decimal("0.40"),
]

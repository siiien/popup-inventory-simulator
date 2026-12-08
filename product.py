"""Product class

- Manages product ID, name, price, base daily demand, weather and temperature demand factors, and image path
- One Product object per product (6 in total)
- Size fixed to Free for all products
"""


class Product:
    def __init__(self, product_id, name, size, price, base_demand, weather_factors,
                 temperature_factors, image_path):
        self._product_id = product_id           # Unique product ID (P01 ~ P06)
        self._name = name                       # Product name
        self._size = size                       # Fixed size Free
        self._price = price                     # Fixed price per unit (KRW)
        self._base_demand = base_demand         # Daily demand when all factors are 1.00
        self._weather_factors = weather_factors  # Demand factors by weather
        self._temperature_factors = temperature_factors  # Demand factors by temperature band
        self._image_path = image_path           # Product image path shown on the allocation screen

    def getPrice(self):
        """Returns the price of one unit (KRW)"""
        return self._price

    def getBaseDemand(self):
        """Returns the base daily demand when all factors are 1.00"""
        return self._base_demand

    def getWeatherFactor(self, weather):
        """Returns the demand factor (Decimal) for the given weather

        - Unregistered weather: raises ValueError
        """
        if weather not in self._weather_factors:
            raise ValueError(f"{self._product_id}: unregistered weather ({weather})")
        return self._weather_factors[weather]

    def getTemperatureFactor(self, temperature_band):
        """Returns the demand factor (Decimal) for the given temperature band

        - Unregistered temperature band: raises ValueError
        """
        if temperature_band not in self._temperature_factors:
            raise ValueError(f"{self._product_id}: unregistered temperature band ({temperature_band})")
        return self._temperature_factors[temperature_band]

    def getProductId(self):
        """Returns the unique product ID"""
        return self._product_id

    def getName(self):
        """Returns the product name"""
        return self._name

    def getImagePath(self):
        """Returns the product image path"""
        return self._image_path

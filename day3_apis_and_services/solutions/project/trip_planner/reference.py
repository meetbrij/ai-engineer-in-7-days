"""Small lookup tables used by the service."""

# ISO 3166 country code -> ISO 4217 currency code (a subset is enough here)
COUNTRY_CURRENCY = {
    "AE": "AED",
    "AU": "AUD",
    "BR": "BRL",
    "CA": "CAD",
    "CH": "CHF",
    "CN": "CNY",
    "DE": "EUR",
    "ES": "EUR",
    "FR": "EUR",
    "GB": "GBP",
    "ID": "IDR",
    "IN": "INR",
    "IT": "EUR",
    "JP": "JPY",
    "NL": "EUR",
    "NZ": "NZD",
    "PT": "EUR",
    "SG": "SGD",
    "TH": "THB",
    "US": "USD",
    "ZA": "ZAR",
}

# WMO weather codes used by Open-Meteo, grouped into short labels
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Fog",
    51: "Drizzle",
    53: "Drizzle",
    55: "Drizzle",
    61: "Rain",
    63: "Rain",
    65: "Heavy rain",
    71: "Snow",
    73: "Snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with hail",
}


def describe_weather(code: int) -> str:
    """Turn a WMO weather code into a label; unknown codes give 'Unknown'."""
    return WEATHER_CODES.get(code, "Unknown")

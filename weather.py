"""weather.py: today's weather for any city, from the free Open-Meteo service. It needs no API key.

    python weather.py Pune
    python weather.py "Leh, India"               a country or state after a comma narrows the search
    python weather.py                            asks for the city
    python weather.py Pune --saved data/saved    the saved answers in data/saved instead of the internet

Done for you: the addresses and settings, Place, the weather-code names and main().
Yours: TODO 1 to TODO 5. Run "python check.py" after each one.

Every function that talks to the internet takes get=requests.get. The program uses the real requests.get;
check.py and --saved pass a stand-in that answers from saved files, so they work without the internet.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import date

import requests

from offline import saved_answers

GEOCODING_URL = 'https://geocoding-api.open-meteo.com/v1/search'
FORECAST_URL = 'https://api.open-meteo.com/v1/forecast'
TIMEOUT = 10            # seconds to wait for an answer before giving up
CURRENT = ['temperature_2m', 'relative_humidity_2m', 'wind_speed_10m', 'weather_code']
DAILY = ['temperature_2m_max', 'temperature_2m_min', 'precipitation_probability_max', 'wind_speed_10m_max',
         'weather_code']

# WMO weather codes, as Open-Meteo's documentation lists them.
WEATHER_CODES = {
    0: 'clear sky', 1: 'mainly clear', 2: 'partly cloudy', 3: 'overcast', 45: 'fog', 48: 'depositing rime fog',
    51: 'light drizzle', 53: 'moderate drizzle', 55: 'dense drizzle', 56: 'light freezing drizzle',
    57: 'dense freezing drizzle', 61: 'slight rain', 63: 'moderate rain', 65: 'heavy rain',
    66: 'light freezing rain', 67: 'heavy freezing rain', 71: 'slight snowfall', 73: 'moderate snowfall',
    75: 'heavy snowfall', 77: 'snow grains', 80: 'slight rain showers', 81: 'moderate rain showers',
    82: 'violent rain showers', 85: 'slight snow showers', 86: 'heavy snow showers', 95: 'thunderstorm',
    96: 'thunderstorm with slight hail', 97: 'heavy thunderstorm', 99: 'thunderstorm with heavy hail',
}


class WeatherError(Exception):
    """A problem to tell the user in plain words, instead of a Traceback."""


@dataclass
class Place:
    name: str
    region: str             # the state or province (admin1); '' when the service gives none
    country: str
    latitude: float
    longitude: float

    def label(self) -> str:
        """'Pune, Maharashtra, India', leaving out any part that is empty."""
        return ', '.join(part for part in (self.name, self.region, self.country) if part)


def describe(code) -> str:
    """A weather code in words: 0 -> 'clear sky'. Done for you."""
    return WEATHER_CODES.get(code, f'weather code {code}')


# ------------------------------------------------------------------------------ TODO 1: one request
def get_json(url: str, params: dict, get=requests.get) -> dict:
    """Ask url with these params, wait at most TIMEOUT seconds, and return the JSON answer as a dict.
    Turn every way this can go wrong into a WeatherError with a plain message:
        it took longer than TIMEOUT          'The weather service did not answer within 10 seconds. ...'
        no connection                        'Could not reach the weather service. Check your internet ...'
        a status other than 200              the service's own reason when it sends one, else the status
        an answer that is not JSON           'The weather service sent an answer that is not JSON.'"""
    try:
        response = get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise WeatherError(f'The weather service did not answer within {TIMEOUT} seconds. Please try again.')
    except requests.exceptions.ConnectionError:
        raise WeatherError('Could not reach the weather service. Check your internet connection.')
    except requests.exceptions.RequestException:
        raise WeatherError('There was a problem contacting the weather service. Please try again.')

    if response.status_code != 200:
        try:
            body = response.json()
            reason = body.get("reason") if isinstance(body, dict) else None
        except ValueError:
            reason = None

        reason = reason or getattr(response, "reason", None) or f"HTTP {response.status_code}"
        raise WeatherError(f"The weather service returned an error: {reason}.")

    try:
        data = response.json()
    except ValueError:
        raise WeatherError('The weather service sent an answer that is not JSON.')

    if not isinstance(data, dict):
        raise WeatherError('The weather service sent an answer that is not JSON.')

    return data


# ------------------------------------------------------------------------------ TODO 2: where is it?
def find_place(name: str, get=requests.get) -> Place:
    """Find a city using the Open-Meteo geocoding service."""
    if not name or not name.strip():
        raise WeatherError('Please type a city name.')

    search_name = name.strip()
    parts = [part.strip() for part in search_name.split(',', 1)]
    city_name = parts[0]
    country_hint = parts[1].casefold() if len(parts) > 1 else None

    data = get_json(
        GEOCODING_URL,
        {
            'name': search_name,
            'count': 1,
            'language': 'en',
            'format': 'json',
        },
        get,
    )

    results = data.get('results') or []

    if country_hint:
        results = [
            result for result in results
            if country_hint in str(result.get('country', '')).casefold()
            or country_hint in str(result.get('admin1', '')).casefold()
        ]

    if not results:
        raise WeatherError(
            f"No place called '{city_name}' was found. "
            f"Check the spelling, or add the country: {city_name}, India."
        )

    result = results[0]

    return Place(
        name=result.get('name', city_name),
        region=result.get('admin1', ''),
        country=result.get('country', ''),
        latitude=float(result['latitude']),
        longitude=float(result['longitude']),
    )
# ------------------------------------------------------------------------------ TODO 3: the forecast
def get_forecast(place: Place, get=requests.get) -> dict:
    """Fetch current weather and the next day's forecast."""
    data = get_json(
        FORECAST_URL,
        {
            'latitude': place.latitude,
            'longitude': place.longitude,
            'current': ','.join(CURRENT),
            'daily': ','.join(DAILY),
            'timezone': 'auto',
            'forecast_days': 1,
        },
        get,
    )

    if not isinstance(data.get('current'), dict) or not isinstance(data.get('daily'), dict):
        raise WeatherError('The weather service did not return a complete forecast. Please try again.')

    return data
# ------------------------------------------------------------------------------ TODO 4: the report
def make_report(place: Place, data: dict) -> str:
    """Format current weather and today's forecast as readable text."""
    current = data.get('current') or {}
    daily = data.get('daily') or {}
    current_units = data.get('current_units') or {}
    daily_units = data.get('daily_units') or {}

    def value_text(value, unit=''):
        if value is None:
            return 'not available'
        if unit.strip() == '%':
            return f'{value}%'
        return f'{value}{(" " + unit) if unit else ""}'

    temperature = value_text(
        current.get('temperature_2m'),
        current_units.get('temperature_2m', '')
    )
    humidity = value_text(
        current.get('relative_humidity_2m'),
        current_units.get('relative_humidity_2m', '')
    )
    wind = value_text(
        current.get('wind_speed_10m'),
        current_units.get('wind_speed_10m', '')
    )
    condition = (
        describe(current.get('weather_code'))
        if current.get('weather_code') is not None
        else 'not available'
    )

    minimum = value_text(
        (daily.get('temperature_2m_min') or [None])[0],
        daily_units.get('temperature_2m_min', '')
    )
    maximum = value_text(
        (daily.get('temperature_2m_max') or [None])[0],
        daily_units.get('temperature_2m_max', '')
    )
    rain = value_text(
        (daily.get('precipitation_probability_max') or [None])[0],
        daily_units.get('precipitation_probability_max', '')
    )
    daily_wind = value_text(
        (daily.get('wind_speed_10m_max') or [None])[0],
        daily_units.get('wind_speed_10m_max', '')
    )

    return (
        f'Weather report for {place.label()}\n'
        f'Current temperature: {temperature}\n'
        f'Conditions: {condition}\n'
        f'Humidity: {humidity}\n'
        f'Wind speed: {wind}\n'
        f"Today's minimum temperature: {minimum}\n"
        f"Today's maximum temperature: {maximum}\n"
        f'Chance of rain: {rain}\n'
        f"Today's maximum wind speed: {daily_wind}"
    )
# ------------------------------------------------------------------------------ TODO 5: all together
def weather_for(name: str, get=requests.get) -> str:
    """Find the place, fetch its forecast and return a readable report."""
    place = find_place(name, get)
    data = get_forecast(place, get)
    return make_report(place, data)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Today's weather for a city, from Open-Meteo.")
    parser.add_argument('city', nargs='*', help='the city, such as Pune or "Leh, India"')
    parser.add_argument('--saved', metavar='FOLDER', help='answer from saved files instead of the internet')
    args = parser.parse_args(argv)
    try:
        name = ' '.join(args.city) or input('City: ')
        get = saved_answers(args.saved) if args.saved else requests.get
        print(weather_for(name, get))
    except WeatherError as err:
        print(f'Sorry: {err}')
        return 1
    except (EOFError, KeyboardInterrupt):
        print()
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

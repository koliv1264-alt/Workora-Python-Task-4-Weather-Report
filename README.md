# Weather Report

A Python command-line application that fetches current weather and today's forecast for a city using the free Open-Meteo API.

**Internship:** Workora Python Development  
**Task:** Task 4 of 7 - Weather Report from a Public API

## Features

- Searches for cities using the Open-Meteo Geocoding API.
- Supports country-specific searches, such as `Leh, India`.
- Fetches current temperature, weather conditions, humidity and wind speed.
- Displays today's minimum and maximum temperature.
- Displays the maximum chance of rain and wind speed.
- Handles unknown cities, connection errors, timeouts and API errors.
- Supports offline testing using saved API responses.
- Does not require an API key.

## Requirements

- Python 3.10 or newer
- Requests library

## Installation

Clone the repository and open its folder.

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Get live weather:

```bash
python weather.py Pune
```

Search for a city with a country:

```bash
python weather.py "Leh, India"
```

Run using saved offline data:

```bash
python weather.py Pune --saved data/saved
```

Run automated checks:

```bash
python check.py
```

## Testing Results

The project passed all 15 automated checks.

Manual tests performed:

- Live weather lookup for Pune - successful.
- Invalid city (`Pnue`) - displayed a clear error message.
- Offline weather lookup using saved data - successful.
- Country-specific Leh search - returned Leh, Ladakh, India.

## Sample Output

```text
Weather report for Pune, Maharashtra, India
Current temperature: 24.5 °C
Conditions: overcast
Humidity: 51%
Wind speed: 4.9 km/h
Today's minimum temperature: 18.0 °C
Today's maximum temperature: 30.6 °C
Chance of rain: 0%
Today's maximum wind speed: 7.1 km/h
```

*Note: Live weather values change over time.*

## Error Handling

- Unknown city: Displays a message asking the user to check the spelling.
- No internet connection: Displays a connection error.
- Slow service: Displays a timeout message.
- API error: Displays the service's error reason when available.

## Data Source

Weather data is provided by [Open-Meteo](https://open-meteo.com/).

Weather data is available under the [Creative Commons Attribution 4.0 International licence](https://creativecommons.org/licenses/by/4.0/).

## What I Learned

Through this project, I learned how to work with public APIs using Python and the Requests library. I practised handling JSON responses, exceptions, timeouts and missing data. I also learned how to test applications using saved responses so that they can be checked without an internet connection.

## Project Screenshot

See `screenshot.png` for an example of the application running in the terminal.

#!/usr/bin/env python3
import argparse
import json
import os
import sys
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
API_BASE_URL = "https://wttr.in"


def load_default_city():
    try:
        with open(CONFIG_FILE) as f:
            for line in f:
                if line.startswith('DEFAULT_CITY='):
                    return line.strip().split('=', 1)[1]
    except FileNotFoundError:
        return None
    return None


def save_default_city(city):
    config = {}
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE) as f:
            for line in f:
                if '=' in line:
                    key, val = line.strip().split('=', 1)
                    config[key] = val

    config['DEFAULT_CITY'] = city

    with open(CONFIG_FILE, 'w') as f:
        for key, val in config.items():
            f.write(f"{key}={val}\n")

    print(f"Default city set to: {city}")


def get_weather_emoji(code):
    code = int(code)
    if code == 113:
        return "☀️"
    elif code == 116:
        return "⛅"
    elif code in (119, 122):
        return "☁️"
    elif code in (143, 248, 260):
        return "🌫"
    elif code in (176, 182, 185, 200, 263, 266, 281, 284, 293, 296, 299, 302, 305, 308, 311, 314, 317, 320, 323, 326, 329, 332, 335, 338, 350, 353, 356, 359, 362, 365, 368, 371, 374, 377, 386, 389, 392, 395):
        if code >= 200 and code < 300:
            return "⛈"
        elif code >= 300 and code < 400:
            return "🌦"
        else:
            return "🌧"
    elif code in (179, 182, 185, 227, 230, 323, 326, 329, 332, 335, 338, 350, 368, 371, 374, 377, 392, 395):
        return "❄️"
    else:
        return "🌈"


def get_weather(city):
    url = f"{API_BASE_URL}/{city}?format=j1"
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0'})

    with urlopen(req) as response:
        data = json.loads(response.read())

    return data


def format_weather(data):
    current = data['current_condition'][0]
    area = data['nearest_area'][0]

    city = area['areaName'][0]['value']
    country = area['country'][0]['value']
    temp = current['temp_C']
    feels_like = current['FeelsLikeC']
    humidity = current['humidity']
    wind_speed = current['windspeedKmph']
    description = current['weatherDesc'][0]['value']
    emoji = get_weather_emoji(current['weatherCode'])

    lines = [
        f"{emoji}  {city}, {country}",
        f"Temperature: {temp}C (feels like {feels_like}C)",
        f"Humidity: {humidity}%",
        f"Wind: {wind_speed} km/h",
        f"{description}"
    ]

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Get current weather for any city!"
    )
    parser.add_argument(
        'city', nargs='?',
        help='City name (e.g. "Mumbai" or "New York")'
    )
    parser.add_argument(
        '--set-default', metavar='CITY',
        help='Save a default city'
    )

    args = parser.parse_args()

    if args.set_default:
        save_default_city(args.set_default)
        return

    city = args.city
    if not city:
        city = load_default_city()
        if not city:
            print("No city provided and no default city saved.")
            print("   Usage: python weather.py Mumbai")
            print("   Or set default: python weather.py --set-default Mumbai")
            sys.exit(1)

    try:
        print(f"Fetching weather for {city}...\n")
        data = get_weather(city)
        print(format_weather(data))
    except HTTPError as e:
        if e.code == 404:
            print(f"City '{city}' not found. Check the spelling.")
        else:
            print(f"HTTP Error {e.code}: {e.reason}")
    except URLError as e:
        print(f"Network error: {e.reason}")
    except Exception as e:
        print(f"Something went wrong: {e}")


if __name__ == '__main__':
    main()

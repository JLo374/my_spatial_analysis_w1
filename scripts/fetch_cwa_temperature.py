import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CWA_API_KEY = os.getenv('CWA_API_KEY')

if not CWA_API_KEY:
    raise ValueError('Please set CWA_API_KEY in .env file')

API_URL = 'https://opendata.cwa.gov.tw/api/v1/rest/datastore/O-A0003-001'

def fetch_weather_data():
    params = {'Authorization': CWA_API_KEY}
    
    try:
        print('Fetching CWA weather data...')
        response = requests.get(API_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data['success'] == 'true':
            return data
        else:
            print('API response failed')
            return None
            
    except requests.exceptions.RequestException as e:
        print(f'API request error: {e}')
        return None

def extract_temperature_data(data):
    temperature_data = []
    
    if not data or 'records' not in data:
        return temperature_data
    
    stations = data['records']['Station']
    
    for station in stations:
        station_name = station.get('StationName', 'Unknown')
        station_id = station.get('StationId', 'Unknown')
        
        coords = station.get('GeoInfo', {}).get('Coordinates', [{}])
        lat = coords[0].get('StationLatitude', 'N/A') if coords else 'N/A'
        lon = coords[0].get('StationLongitude', 'N/A') if coords else 'N/A'
        obs_time = station.get('ObsTime', {}).get('DateTime', 'N/A')
        
        weather_elements = station.get('WeatherElement', {})
        air_temp = weather_elements.get('AirTemperature', 'N/A')
        
        if air_temp != 'N/A' and air_temp:
            temperature_data.append({
                'station_id': station_id,
                'station_name': station_name,
                'latitude': lat,
                'longitude': lon,
                'temperature': air_temp,
                'obs_time': obs_time
            })
    
    return temperature_data

def save_to_json(data, filename):
    output_path = os.path.join('outputs', filename)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f'Data saved to: {output_path}')

def display_temperature_summary(temp_data):
    if not temp_data:
        print('No temperature data')
        return
    
    print('=' * 80)
    print('CWA Automatic Weather Station Real-time Temperature Data')
    print(f'Total records: {len(temp_data)}')
    print('=' * 80)
    
    print(f'{"Station Name":<20} {"Station ID":<12} {"Temp(C)":<10} {"Observation Time"}')
    print('-' * 80)
    
    for record in temp_data[:10]:
        print(f'{record["station_name"]:<20} {record["station_id"]:<12} {record["temperature"]:<10} {record["obs_time"]}')
    
    if len(temp_data) > 10:
        print(f'... {len(temp_data) - 10} more records')
    
    temps = [float(record['temperature']) for record in temp_data if record['temperature'] != 'N/A']
    if temps:
        print('Statistics:')
        print(f'  Max Temp: {max(temps):.1f} C')
        print(f'  Min Temp: {min(temps):.1f} C')
        print(f'  Avg Temp: {sum(temps)/len(temps):.1f} C')

def main():
    raw_data = fetch_weather_data()
    
    if not raw_data:
        print('Failed to fetch weather data')
        return
    
    temperature_data = extract_temperature_data(raw_data)
    display_temperature_summary(temperature_data)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    save_to_json(raw_data, f'cwa_weather_raw_{timestamp}.json')
    save_to_json(temperature_data, f'cwa_temperature_{timestamp}.json')
    
    print(f'Completed! Retrieved {len(temperature_data)} stations temperature data')

if __name__ == '__main__':
    main()

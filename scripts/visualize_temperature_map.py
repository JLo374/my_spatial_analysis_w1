import os
import requests
import json
from datetime import datetime
from dotenv import load_dotenv
import folium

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
        
        if air_temp != 'N/A' and air_temp and lat != 'N/A' and lon != 'N/A':
            try:
                temp_value = float(air_temp)
                if -10 <= temp_value <= 50:
                    temperature_data.append({
                        'station_id': station_id,
                        'station_name': station_name,
                        'latitude': float(lat),
                        'longitude': float(lon),
                        'temperature': temp_value,
                        'obs_time': obs_time
                    })
            except (ValueError, TypeError):
                continue
    
    return temperature_data

def get_temperature_color(temp):
    if temp < 20:
        return 'blue'
    elif temp <= 28:
        return 'green'
    else:
        return 'orange'

def create_temperature_map(temp_data):
    if not temp_data:
        print('No temperature data to display')
        return None
    
    taiwan_center = [23.5, 121.0]
    m = folium.Map(location=taiwan_center, zoom_start=8, tiles='OpenStreetMap')
    
    for station in temp_data:
        lat = station['latitude']
        lon = station['longitude']
        name = station['station_name']
        temp = station['temperature']
        station_id = station['station_id']
        obs_time = station['obs_time']
        
        color = get_temperature_color(temp)
        
        popup_html = f'''
        <div style="font-family: Arial; min-width: 200px;">
            <h4 style="margin: 0 0 10px 0; color: #333;">{name}</h4>
            <table style="width: 100%; border-collapse: collapse;">
                <tr>
                    <td style="padding: 5px;"><b>Station ID:</b></td>
                    <td style="padding: 5px;">{station_id}</td>
                </tr>
                <tr>
                    <td style="padding: 5px;"><b>Temperature:</b></td>
                    <td style="padding: 5px; color: {color}; font-size: 18px; font-weight: bold;">{temp} C</td>
                </tr>
                <tr>
                    <td style="padding: 5px;"><b>Observation:</b></td>
                    <td style="padding: 5px; font-size: 11px;">{obs_time}</td>
                </tr>
            </table>
        </div>
        '''
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=8,
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f'{name}: {temp} C',
            color=color,
            fill=True,
            fillColor=color,
            fillOpacity=0.7,
            weight=2
        ).add_to(m)
    
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; right: 50px; width: 200px; height: 140px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px; border-radius: 5px;">
        <p style="margin: 0 0 10px 0; font-weight: bold;">Temperature Legend</p>
        <p style="margin: 5px 0;"><span style="color: blue; font-size: 20px;">&#9679;</span> < 20 C (Cold)</p>
        <p style="margin: 5px 0;"><span style="color: green; font-size: 20px;">&#9679;</span> 20-28 C (Comfortable)</p>
        <p style="margin: 5px 0;"><span style="color: orange; font-size: 20px;">&#9679;</span> > 28 C (Hot)</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(legend_html))
    
    return m

def main():
    raw_data = fetch_weather_data()
    
    if not raw_data:
        print('Failed to fetch weather data')
        return
    
    temperature_data = extract_temperature_data(raw_data)
    
    print(f'Retrieved {len(temperature_data)} valid stations with temperature data')
    
    if temperature_data:
        temps = [record['temperature'] for record in temperature_data]
        print(f'Temperature range: {min(temps):.1f} C to {max(temps):.1f} C')
        print(f'Average temperature: {sum(temps)/len(temps):.1f} C')
        
        cold_count = sum(1 for t in temps if t < 20)
        comfortable_count = sum(1 for t in temps if 20 <= t <= 28)
        hot_count = sum(1 for t in temps if t > 28)
        
        print(f'\\nColor distribution:')
        print(f'  Blue (< 20 C): {cold_count} stations')
        print(f'  Green (20-28 C): {comfortable_count} stations')
        print(f'  Orange (> 28 C): {hot_count} stations')
    
    print('\\nCreating temperature map...')
    temp_map = create_temperature_map(temperature_data)
    
    if temp_map:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        map_filename = f'outputs/temperature_map_{timestamp}.html'
        temp_map.save(map_filename)
        print(f'Temperature map saved to: {map_filename}')
        
        json_filename = f'outputs/temperature_data_{timestamp}.json'
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(temperature_data, f, ensure_ascii=False, indent=2)
        print(f'Temperature data saved to: {json_filename}')
        
        print(f'\\nOpen {map_filename} in your browser to view the interactive map!')

if __name__ == '__main__':
    main()

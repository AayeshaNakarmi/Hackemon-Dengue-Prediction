import requests
import pandas as pd
import time
from datetime import datetime, timedelta
import os
import json
import logging
from typing import Dict, List, Optional

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class NepalWeatherCollector:
    def __init__(self, api_key: str, base_url: str = "https://api.weatherbit.io/v2.0"):
        """
        Initialize the weather data collector
        
        Args:
            api_key: Your Weatherbit API key
            base_url: API base URL (default for Weatherbit)
        """
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        
        # Nepal districts with their coordinates (district center/headquarters)
        self.nepal_districts = {
            "Kathmandu": {"lat": 27.7172, "lon": 85.3240, "province": "Bagmati"},
            "Lalitpur": {"lat": 27.6588, "lon": 85.3247, "province": "Bagmati"},
            "Bhaktapur": {"lat": 27.6710, "lon": 85.4298, "province": "Bagmati"},
            "Chitwan": {"lat": 27.5291, "lon": 84.3542, "province": "Bagmati"},
            "Makwanpur": {"lat": 27.4327, "lon": 85.0469, "province": "Bagmati"},
            "Rasuwa": {"lat": 28.1167, "lon": 85.3333, "province": "Bagmati"},
            "Dhading": {"lat": 27.8667, "lon": 84.9000, "province": "Bagmati"},
            "Nuwakot": {"lat": 27.9167, "lon": 85.1667, "province": "Bagmati"},
            "Sindhupalchok": {"lat": 27.9500, "lon": 85.6833, "province": "Bagmati"},
            "Kavrepalanchok": {"lat": 27.5500, "lon": 85.5833, "province": "Bagmati"},
            "Ramechhap": {"lat": 27.3333, "lon": 86.0833, "province": "Bagmati"},
            "Dolakha": {"lat": 27.6667, "lon": 86.1667, "province": "Bagmati"},
            "Sindhuli": {"lat": 27.2667, "lon": 85.9667, "province": "Bagmati"},
            
            # Province 1 (Koshi)
            "Jhapa": {"lat": 26.3467, "lon": 87.9000, "province": "Koshi"},
            "Ilam": {"lat": 26.9089, "lon": 87.9291, "province": "Koshi"},
            "Panchthar": {"lat": 27.1958, "lon": 87.5917, "province": "Koshi"},
            "Taplejung": {"lat": 27.3500, "lon": 87.6667, "province": "Koshi"},
            "Morang": {"lat": 26.6500, "lon": 87.2833, "province": "Koshi"},
            "Sunsari": {"lat": 26.6280, "lon": 87.1711, "province": "Koshi"},
            "Dhankuta": {"lat": 26.9833, "lon": 87.3333, "province": "Koshi"},
            "Terhathum": {"lat": 27.1167, "lon": 87.4500, "province": "Koshi"},
            "Sankhuwasabha": {"lat": 27.4667, "lon": 87.1667, "province": "Koshi"},
            "Bhojpur": {"lat": 27.1667, "lon": 87.0500, "province": "Koshi"},
            "Solukhumbu": {"lat": 27.6167, "lon": 86.7167, "province": "Koshi"},
            "Okhaldhunga": {"lat": 27.3167, "lon": 86.5000, "province": "Koshi"},
            "Khotang": {"lat": 27.0833, "lon": 86.8333, "province": "Koshi"},
            "Udayapur": {"lat": 26.8500, "lon": 86.5500, "province": "Koshi"},
            
            # Madhesh Province
            "Saptari": {"lat": 26.6000, "lon": 86.9333, "province": "Madhesh"},
            "Siraha": {"lat": 26.6583, "lon": 86.2061, "province": "Madhesh"},
            "Dhanusha": {"lat": 26.7472, "lon": 85.9500, "province": "Madhesh"},
            "Mahottari": {"lat": 26.8333, "lon": 85.7500, "province": "Madhesh"},
            "Sarlahi": {"lat": 26.9333, "lon": 85.5333, "province": "Madhesh"},
            "Bara": {"lat": 27.0167, "lon": 84.9500, "province": "Madhesh"},
            "Parsa": {"lat": 27.0500, "lon": 84.6167, "province": "Madhesh"},
            "Rautahat": {"lat": 27.1667, "lon": 85.1667, "province": "Madhesh"},
            
            # Gandaki Province
            "Gorkha": {"lat": 28.0000, "lon": 84.6333, "province": "Gandaki"},
            "Lamjung": {"lat": 28.2333, "lon": 84.3833, "province": "Gandaki"},
            "Tanahu": {"lat": 27.9167, "lon": 84.2500, "province": "Gandaki"},
            "Syangja": {"lat": 28.0833, "lon": 83.8667, "province": "Gandaki"},
            "Kaski": {"lat": 28.2096, "lon": 83.9856, "province": "Gandaki"},
            "Manang": {"lat": 28.6667, "lon": 84.0167, "province": "Gandaki"},
            "Mustang": {"lat": 28.7833, "lon": 83.7333, "province": "Gandaki"},
            "Parbat": {"lat": 28.2333, "lon": 83.6833, "province": "Gandaki"},
            "Baglung": {"lat": 28.2667, "lon": 83.5833, "province": "Gandaki"},
            "Myagdi": {"lat": 28.6000, "lon": 83.5667, "province": "Gandaki"},
            "Nawalpur": {"lat": 27.6167, "lon": 84.1000, "province": "Gandaki"},
            
            # Lumbini Province
            "Kapilvastu": {"lat": 27.5667, "lon": 83.0500, "province": "Lumbini"},
            "Parasi": {"lat": 27.5167, "lon": 83.4833, "province": "Lumbini"},
            "Rupandehi": {"lat": 27.4833, "lon": 83.4667, "province": "Lumbini"},
            "Arghakhanchi": {"lat": 28.1000, "lon": 83.1167, "province": "Lumbini"},
            "Gulmi": {"lat": 28.0833, "lon": 83.2667, "province": "Lumbini"},
            "Palpa": {"lat": 27.8667, "lon": 83.5500, "province": "Lumbini"},
            "Dang": {"lat": 28.0333, "lon": 82.3000, "province": "Lumbini"},
            "Pyuthan": {"lat": 28.1000, "lon": 82.8667, "province": "Lumbini"},
            "Rolpa": {"lat": 28.2500, "lon": 82.6333, "province": "Lumbini"},
            "Eastern Rukum": {"lat": 28.6167, "lon": 82.5333, "province": "Lumbini"},
            "Banke": {"lat": 28.1500, "lon": 81.6167, "province": "Lumbini"},
            "Bardiya": {"lat": 28.3333, "lon": 81.3000, "province": "Lumbini"},
            
            # Karnali Province
            "Western Rukum": {"lat": 28.5833, "lon": 82.2000, "province": "Karnali"},
            "Salyan": {"lat": 28.3833, "lon": 82.1667, "province": "Karnali"},
            "Dolpa": {"lat": 28.9833, "lon": 82.8167, "province": "Karnali"},
            "Humla": {"lat": 30.1167, "lon": 81.7833, "province": "Karnali"},
            "Jumla": {"lat": 29.2833, "lon": 82.1833, "province": "Karnali"},
            "Kalikot": {"lat": 29.1000, "lon": 81.2167, "province": "Karnali"},
            "Mugu": {"lat": 29.6833, "lon": 82.1833, "province": "Karnali"},
            "Surkhet": {"lat": 28.6000, "lon": 81.6167, "province": "Karnali"},
            "Dailekh": {"lat": 28.8500, "lon": 81.7167, "province": "Karnali"},
            "Jajarkot": {"lat": 28.7000, "lon": 82.1833, "province": "Karnali"},
            
            # Sudurpashchim Province
            "Bajura": {"lat": 29.5500, "lon": 81.6667, "province": "Sudurpashchim"},
            "Bajhang": {"lat": 29.5333, "lon": 81.2000, "province": "Sudurpashchim"},
            "Achham": {"lat": 29.2833, "lon": 81.2167, "province": "Sudurpashchim"},
            "Doti": {"lat": 29.2667, "lon": 80.9833, "province": "Sudurpashchim"},
            "Kailali": {"lat": 28.4167, "lon": 80.7500, "province": "Sudurpashchim"},
            "Kanchanpur": {"lat": 28.8333, "lon": 80.1667, "province": "Sudurpashchim"},
            "Dadeldhura": {"lat": 29.3000, "lon": 80.5833, "province": "Sudurpashchim"},
            "Baitadi": {"lat": 29.5333, "lon": 80.4667, "province": "Sudurpashchim"},
            "Darchula": {"lat": 29.8500, "lon": 80.5500, "province": "Sudurpashchim"},
            
            # Additional districts
            "Mahakali": {"lat": 29.6667, "lon": 80.9167, "province": "Sudurpashchim"},
            "Seti": {"lat": 29.5000, "lon": 81.2167, "province": "Sudurpashchim"},
            "Bheri": {"lat": 28.5000, "lon": 82.0000, "province": "Karnali"},
            "Rapti": {"lat": 28.1667, "lon": 82.5000, "province": "Lumbini"},
            "Sagarmatha": {"lat": 27.8000, "lon": 86.5000, "province": "Koshi"},
            "Janakpur": {"lat": 26.7289, "lon": 85.9256, "province": "Madhesh"},
            "Narayani": {"lat": 27.4000, "lon": 84.5000, "province": "Bagmati"},
            "Gandaki": {"lat": 28.2000, "lon": 84.0000, "province": "Gandaki"},
            "Dhawalagiri": {"lat": 28.7000, "lon": 83.5000, "province": "Gandaki"},
            "Karnali": {"lat": 29.0000, "lon": 82.0000, "province": "Karnali"},
            "Mahakali": {"lat": 29.7000, "lon": 80.8000, "province": "Sudurpashchim"},
        }
    
    def get_historical_weather(self, lat: float, lon: float, start_date: str, end_date: str) -> Optional[Dict]:
        """
        Get historical weather data for a specific location and date range
        
        Args:
            lat: Latitude
            lon: Longitude
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)
            
        Returns:
            Weather data dictionary or None if error
        """
        url = f"{self.base_url}/history/daily"
        
        params = {
            'lat': lat,
            'lon': lon,
            'start_date': start_date,
            'end_date': end_date,
            'key': self.api_key,
            'units': 'M'  # Metric units
        }
        
        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed for {lat}, {lon}: {e}")
            return None
    
    def process_weather_data(self, data: Dict, district: str, province: str) -> List[Dict]:
        """
        Process raw weather data into structured format
        
        Args:
            data: Raw weather data from API
            district: District name
            province: Province name
            
        Returns:
            List of processed daily weather records
        """
        processed_data = []
        
        if 'data' not in data:
            logger.warning(f"No data found for {district}")
            return processed_data
        
        for day_data in data['data']:
            record = {
                'district': district,
                'province': province,
                'date': day_data.get('datetime'),
                'latitude': data.get('lat'),
                'longitude': data.get('lon'),
                'temp_max': day_data.get('max_temp'),
                'temp_min': day_data.get('min_temp'),
                'temp_avg': day_data.get('temp'),
                'precipitation': day_data.get('precip'),
                'humidity': day_data.get('rh'),
                'wind_speed': day_data.get('wind_spd'),
                'wind_direction': day_data.get('wind_dir'),
                'pressure': day_data.get('pres'),
                'visibility': day_data.get('vis'),
                'uv_index': day_data.get('uv'),
                'solar_radiation': day_data.get('solar_rad'),
                'snow_depth': day_data.get('snow_depth'),
                'snowfall': day_data.get('snow'),
                'weather_description': day_data.get('weather', {}).get('description'),
                'weather_code': day_data.get('weather', {}).get('code'),
                'clouds': day_data.get('clouds'),
                'dewpoint': day_data.get('dewpt')
            }
            processed_data.append(record)
        
        return processed_data
    
    def collect_data_for_year(self, year: int, delay: float = 1.0) -> pd.DataFrame:
        """
        Collect weather data for all districts for a specific year
        
        Args:
            year: Year to collect data for
            delay: Delay between API calls (seconds)
            
        Returns:
            DataFrame with all weather data for the year
        """
        start_date = f"{year}-01-01"
        end_date = f"{year}-12-31"
        
        all_data = []
        
        logger.info(f"Starting data collection for year {year}")
        
        for i, (district, coords) in enumerate(self.nepal_districts.items()):
            logger.info(f"Processing {district} ({i+1}/{len(self.nepal_districts)})")
            
            # Get weather data
            weather_data = self.get_historical_weather(
                coords['lat'], 
                coords['lon'], 
                start_date, 
                end_date
            )
            
            if weather_data:
                processed_data = self.process_weather_data(
                    weather_data, 
                    district, 
                    coords['province']
                )
                all_data.extend(processed_data)
                logger.info(f"Successfully collected {len(processed_data)} days for {district}")
            else:
                logger.error(f"Failed to collect data for {district}")
            
            # Rate limiting
            time.sleep(delay)
        
        return pd.DataFrame(all_data)
    
    def collect_all_data(self, start_year: int = 2015, end_year: int = 2025, 
                        output_dir: str = "nepal_weather_data", delay: float = 1.0) -> None:
        """
        Collect weather data for all districts from start_year to end_year
        
        Args:
            start_year: Starting year for data collection
            end_year: Ending year for data collection
            output_dir: Directory to save output files
            delay: Delay between API calls (seconds)
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        
        all_years_data = []
        
        for year in range(start_year, end_year + 1):
            try:
                yearly_data = self.collect_data_for_year(year, delay)
                
                if not yearly_data.empty:
                    # Save yearly data
                    yearly_file = os.path.join(output_dir, f"nepal_weather_{year}.csv")
                    yearly_data.to_csv(yearly_file, index=False)
                    logger.info(f"Saved {len(yearly_data)} records for {year} to {yearly_file}")
                    
                    all_years_data.append(yearly_data)
                else:
                    logger.warning(f"No data collected for year {year}")
                    
            except Exception as e:
                logger.error(f"Error processing year {year}: {e}")
                continue
        
        # Combine all years and save master file
        if all_years_data:
            combined_data = pd.concat(all_years_data, ignore_index=True)
            master_file = os.path.join(output_dir, "nepal_weather_complete_2015_2025.csv")
            combined_data.to_csv(master_file, index=False)
            
            logger.info(f"Complete dataset saved to {master_file}")
            logger.info(f"Total records: {len(combined_data)}")
            
            # Generate summary statistics
            self.generate_summary_report(combined_data, output_dir)
    
    def generate_summary_report(self, data: pd.DataFrame, output_dir: str) -> None:
        """
        Generate a summary report of the collected data
        
        Args:
            data: Combined weather data DataFrame
            output_dir: Output directory for saving report
        """
        summary = {
            'total_records': len(data),
            'districts_covered': data['district'].nunique(),
            'date_range': {
                'start': data['date'].min(),
                'end': data['date'].max()
            },
            'provinces': list(data['province'].unique()),
            'districts_by_province': data.groupby('province')['district'].nunique().to_dict(),
            'data_completeness': {
                'temperature': data['temp_avg'].notna().sum() / len(data) * 100,
                'precipitation': data['precipitation'].notna().sum() / len(data) * 100,
                'humidity': data['humidity'].notna().sum() / len(data) * 100
            }
        }
        
        # Save summary as JSON
        summary_file = os.path.join(output_dir, "data_summary.json")
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        logger.info("Summary report generated")
        print("\n" + "="*50)
        print("DATA COLLECTION SUMMARY")
        print("="*50)
        print(f"Total records collected: {summary['total_records']:,}")
        print(f"Districts covered: {summary['districts_covered']}")
        print(f"Date range: {summary['date_range']['start']} to {summary['date_range']['end']}")
        print(f"Provinces: {', '.join(summary['provinces'])}")
        print("\nData completeness:")
        for field, percentage in summary['data_completeness'].items():
            print(f"  {field}: {percentage:.1f}%")
    
    def test_api_connection(self) -> bool:
        """
        Test API connection with a single request
        
        Returns:
            True if API is working, False otherwise
        """
        logger.info("Testing API connection...")
        
        # Test with Kathmandu coordinates
        test_data = self.get_historical_weather(
            27.7172, 85.3240, 
            "2024-01-01", "2024-01-02"
        )
        
        if test_data and 'data' in test_data:
            logger.info("API connection successful!")
            return True
        else:
            logger.error("API connection failed!")
            return False

def main():
    """
    Main function to run the weather data collection
    """
    # Configuration
    API_KEY = "YOUR_API_KEY_HERE"  # Replace with your actual API key
    START_YEAR = 2015
    END_YEAR = 2025
    OUTPUT_DIR = "nepal_weather_data"
    DELAY_BETWEEN_CALLS = 1.0  # Seconds (adjust based on your API plan)
    
    # Initialize collector
    collector = NepalWeatherCollector(API_KEY)
    
    # Test API connection first
    if not collector.test_api_connection():
        print("Please check your API key and internet connection.")
        return
    
    print(f"Starting collection for {len(collector.nepal_districts)} districts")
    print(f"Date range: {START_YEAR} to {END_YEAR}")
    print(f"Estimated API calls: {len(collector.nepal_districts) * (END_YEAR - START_YEAR + 1)}")
    
    # Ask for confirmation
    confirm = input("Do you want to proceed? (y/n): ").lower().strip()
    if confirm != 'y':
        print("Data collection cancelled.")
        return
    
    # Start data collection
    start_time = datetime.now()
    collector.collect_all_data(START_YEAR, END_YEAR, OUTPUT_DIR, DELAY_BETWEEN_CALLS)
    end_time = datetime.now()
    
    print(f"\nData collection completed in {end_time - start_time}")

# Alternative function for collecting data in smaller chunks (recommended for large datasets)
def collect_data_by_chunks(api_key: str, chunk_size_months: int = 6):
    """
    Collect data in smaller time chunks to avoid API limits and memory issues
    
    Args:
        api_key: Your API key
        chunk_size_months: Number of months per chunk
    """
    collector = NepalWeatherCollector(api_key)
    
    if not collector.test_api_connection():
        print("API connection failed. Please check your API key.")
        return
    
    start_date = datetime(2015, 1, 1)
    end_date = datetime(2025, 12, 31)
    current_date = start_date
    
    chunk_number = 1
    
    while current_date <= end_date:
        chunk_end = min(
            current_date + timedelta(days=chunk_size_months * 30),
            end_date
        )
        
        logger.info(f"Processing chunk {chunk_number}: {current_date.date()} to {chunk_end.date()}")
        
        chunk_data = []
        
        for district, coords in collector.nepal_districts.items():
            weather_data = collector.get_historical_weather(
                coords['lat'], 
                coords['lon'],
                current_date.strftime("%Y-%m-%d"),
                chunk_end.strftime("%Y-%m-%d")
            )
            
            if weather_data:
                processed_data = collector.process_weather_data(
                    weather_data, 
                    district, 
                    coords['province']
                )
                chunk_data.extend(processed_data)
            
            time.sleep(1.0)  # Rate limiting
        
        # Save chunk data
        if chunk_data:
            chunk_df = pd.DataFrame(chunk_data)
            chunk_file = f"nepal_weather_chunk_{chunk_number}_{current_date.strftime('%Y%m')}_to_{chunk_end.strftime('%Y%m')}.csv"
            chunk_df.to_csv(chunk_file, index=False)
            logger.info(f"Saved chunk {chunk_number} with {len(chunk_data)} records")
        
        current_date = chunk_end + timedelta(days=1)
        chunk_number += 1

if __name__ == "__main__":
    main()

# Usage examples:

# Basic usage:
collector = NepalWeatherCollector("your-api-key")
collector.collect_all_data(2015, 2025)

# Collect data in chunks (recommended for large datasets):
collect_data_by_chunks("ffc8684359dc4c12a44b75aa4a44be04", chunk_size_months=6)

"""
# Collect data for specific year only:
collector = NepalWeatherCollector("your-api-key")
data_2024 = collector.collect_data_for_year(2024)
data_2024.to_csv("nepal_weather_2024.csv", index=False)
"""
import sys
import os
import random
from datetime import datetime, timedelta
import pandas as pd

# Add the parent directory to the path so we can import the app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.models import AppMetrics, init_db, SessionLocal

# Sample data
APP_NAMES = [
    "TikTok", "Instagram", "Facebook", "WhatsApp", "Snapchat",
    "Twitter", "YouTube", "Netflix", "Spotify", "Pinterest",
    "LinkedIn", "Telegram", "Discord", "Twitch", "Reddit"
]

PLATFORMS = ["iOS", "Android"]

COUNTRIES = [
    "United States", "China", "India", "Brazil", "Russia",
    "United Kingdom", "Germany", "France", "Japan", "South Korea",
    "Canada", "Australia", "Mexico", "Spain", "Italy"
]


def generate_sample_data(start_date="2024-01-01", end_date="2025-07-31"):
    """
    Generate sample data for the app_metrics table.
    """
    print("Generating sample data...")
    
    # Convert string dates to datetime objects
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    
    # Create a list to store all the data
    data = []
    
    # Generate data for each day in the date range
    current_date = start
    while current_date <= end:
        for app_name in APP_NAMES:
            for platform in PLATFORMS:
                for country in COUNTRIES:
                    # Generate random metrics
                    installs = random.randint(100, 10000)
                    in_app_revenue = round(random.uniform(100, 5000), 2)
                    ads_revenue = round(random.uniform(50, 3000), 2)
                    ua_cost = round(random.uniform(50, 2000), 2)
                    
                    # Add some trends and patterns
                    # More installs on weekends
                    if current_date.weekday() >= 5:  # Saturday or Sunday
                        installs = int(installs * 1.5)
                    
                    # Higher revenue for popular apps
                    if app_name in ["TikTok", "Instagram", "Facebook"]:
                        in_app_revenue *= 1.5
                        ads_revenue *= 1.8
                    
                    # Higher UA costs for competitive markets
                    if country in ["United States", "China", "United Kingdom"]:
                        ua_cost *= 1.4
                    
                    # Add seasonal trends
                    # Holiday season (December)
                    if current_date.month == 12:
                        installs = int(installs * 1.3)
                        in_app_revenue *= 1.4
                    
                    # Summer vacation (June-August)
                    if 6 <= current_date.month <= 8:
                        installs = int(installs * 1.2)
                    
                    # Create a record
                    data.append({
                        "app_name": app_name,
                        "platform": platform,
                        "date": current_date.date(),
                        "country": country,
                        "installs": installs,
                        "in_app_revenue": in_app_revenue,
                        "ads_revenue": ads_revenue,
                        "ua_cost": ua_cost
                    })
        
        # Move to the next day
        current_date += timedelta(days=1)
    
    return data


def insert_data_to_db(data):
    """
    Insert the generated data into the database.
    """
    print(f"Inserting {len(data)} records into the database...")
    
    # Initialize the database
    init_db()
    
    # Create a database session
    db = SessionLocal()
    
    try:
        # Convert data to DataFrame for batch insertion
        df = pd.DataFrame(data)
        
        # Insert data in batches to avoid memory issues
        batch_size = 1000
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i+batch_size]
            records = batch.to_dict('records')
            db.bulk_insert_mappings(AppMetrics, records)
            db.commit()
            print(f"Inserted batch {i//batch_size + 1}/{(len(df)-1)//batch_size + 1}")
        
        print("Data insertion completed successfully!")
    except Exception as e:
        db.rollback()
        print(f"Error inserting data: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    # Generate sample data
    data = generate_sample_data()
    
    # Insert data into the database
    insert_data_to_db(data)
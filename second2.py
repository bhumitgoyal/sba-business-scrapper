import os
import re
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time

def clean_illegal_chars(value):
    """Remove illegal characters for Excel"""
    if isinstance(value, str):
        return re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F]', '', value)
    return value

def extract_email_and_website(driver, url):
    """
    Extract email and website from the profile page using Selenium
    """
    try:
        # Navigate to the URL
        driver.get(url)
        
        # Wait for the page to load - wait for data fields to appear
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "ProfileOverviewSection_data-field__dqQ8I")))
        
        # Give it a moment for all content to render
        time.sleep(2)
        
        email = None
        website = None
        
        # Find all data fields
        data_fields = driver.find_elements(By.CLASS_NAME, "ProfileOverviewSection_data-field__dqQ8I")
        
        for field in data_fields:
            try:
                # Find the label
                label = field.find_element(By.CLASS_NAME, "ProfileOverviewSection_label__2AbkE")
                label_text = label.text.strip().lower()
                
                # Extract email
                if 'email' in label_text:
                    try:
                        email_link = field.find_element(By.CSS_SELECTOR, "a[href^='mailto:']")
                        email = email_link.text.strip()
                    except NoSuchElementException:
                        pass
                
                # Extract website (both "Website" and "Additional website")
                elif 'website' in label_text:
                    try:
                        website_link = field.find_element(By.CSS_SELECTOR, "a.usa-link")
                        if not website:  # Only capture first website found
                            website = website_link.get_attribute('href') or website_link.text.strip()
                    except NoSuchElementException:
                        pass
            
            except Exception as e:
                continue
        
        return email, website
    
    except TimeoutException:
        print(f"  Timeout waiting for page to load")
        return None, None
    except Exception as e:
        print(f"  Error: {e}")
        return None, None

def main():
    # Read the CSV file
    print("Reading sba_companies.csv...")
    # Get directory of current .py file
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    # Build CSV path
    csv_path = os.path.join(BASE_DIR, "sba_companies.csv")

    # Read CSV
    df = pd.read_csv(csv_path)
    
    # Check if 'Profile URL' column exists
    if 'Profile URL' not in df.columns:
        print("Error: 'Profile URL' column not found in CSV file")
        return
    
    # Add new columns if they don't exist
    if 'email' not in df.columns:
        df['email'] = None
    if 'website' not in df.columns:
        df['website'] = None
    
    # Setup Chrome driver with headless option
    print("Setting up Chrome driver...")
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # Run in background
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
    
    # Initialize the driver
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        # Process each row
        total_rows = len(df)
        output_filename = "sba_companies_updated.xlsx"
        output_path = os.path.join(BASE_DIR, output_filename)
        
        for index, row in df.iterrows():
            profile_url = row['Profile URL']
            
            # Skip if URL is empty or NaN
            if pd.isna(profile_url) or profile_url == '':
                print(f"Row {index + 1}/{total_rows}: Skipping empty URL")
                continue
            
            print(f"Processing row {index + 1}/{total_rows}: {profile_url}")
            
            # Extract email and website
            email, website = extract_email_and_website(driver, profile_url)
            
            # Update the dataframe
            df.at[index, 'email'] = email
            df.at[index, 'website'] = website
            
            print(f"  Email: {email}")
            print(f"  Website: {website}")
            
            # Small delay between requests
            time.sleep(1)
            
            # Save progress every 50 rows
            if (index + 1) % 50 == 0:
                df_clean = df.applymap(clean_illegal_chars) if hasattr(df, 'applymap') else df.map(clean_illegal_chars)
                df_clean.to_excel(output_path, index=False, engine='openpyxl')
                print(f"  Progress saved at row {index + 1}")
        
        # Save the final updated file
        df_clean = df.applymap(clean_illegal_chars) if hasattr(df, 'applymap') else df.map(clean_illegal_chars)
        df_clean.to_excel(output_path, index=False, engine='openpyxl')
        print(f"\nData extraction complete! Updated file saved at:\n{output_path}")
    
    finally:
        # Close the driver
        driver.quit()
        print("Browser closed.")

if __name__ == "__main__":
    main()
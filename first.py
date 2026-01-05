from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

def scrape_sba(keyword):
    options = Options()
    # options.add_argument("--headless=new")  # Uncomment to hide browser
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 20)

    driver.get("https://search.certifications.sba.gov/advanced")

    # --- Search for the keyword ---
    try:
        search_box = wait.until(EC.presence_of_element_located((By.ID, "search-input")))
        search_box.clear()
        search_box.send_keys(keyword)
        time.sleep(1)
        search_box.send_keys(Keys.RETURN)
        print(f"🔍 Searching for '{keyword}'...")
        time.sleep(5)
    except Exception as e:
        print(f"❌ Error finding or interacting with search box: {e}")
        driver.quit()
        return []

    all_data = []
    page = 1

    while True:
        print(f"📄 Scraping page {page}...")

        # Wait for table to load
        try:
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "div.AdvancedSearchV2_table-wrapper__voZgb table")
            ))
        except:
            print("⚠️ No table found — possibly JS still loading.")
            time.sleep(3)
            continue

        # Scrape table rows
        try:
            rows = driver.find_elements(By.CSS_SELECTOR, "div.AdvancedSearchV2_table-wrapper__voZgb table tbody tr")
            for row in rows:
                cols = row.find_elements(By.TAG_NAME, "td")
                if len(cols) >= 5:
                    # --- Get the business name and link ---
                    try:
                        link_el = cols[0].find_element(By.TAG_NAME, "a")
                        business_name = link_el.text.strip()
                        relative_link = link_el.get_attribute("href")

                        # If link is relative (starts with "/profile"), add full base URL
                        if relative_link.startswith("/"):
                            full_link = "https://search.certifications.sba.gov" + relative_link
                        else:
                            full_link = relative_link
                    except:
                        business_name = cols[0].text.strip()
                        full_link = "N/A"

                    all_data.append({
                        "Business Name": business_name,
                        "Capabilities": cols[1].text.strip(),
                        "Certifications": cols[2].text.strip(),
                        "Contact": cols[3].text.strip(),
                        # Store link instead of address text
                        "Profile URL": full_link
                    })
        except Exception as e:
            print("⚠️ Error while scraping rows:", e)

        # --- Pagination ---
        try:
            next_button = wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "button.usa-pagination__next-page")
            ))

            if next_button.get_attribute("disabled") is not None:
                print("🚫 No more pages.")
                break

            driver.execute_script("arguments[0].click();", next_button)
            page += 1
            time.sleep(4)
        except Exception:
            print("✅ Finished all pages or pagination not found.")
            break

    driver.quit()
    return all_data


if __name__ == "__main__":
    keyword = input("Enter keyword (e.g. packaging, construction): ").strip()
    print(f"🔍 Starting scrape for '{keyword}'...")
    data = scrape_sba(keyword)
    if data:
        df = pd.DataFrame(data)
        df.to_csv("sba_companies.csv", index=False)
        print(f"✅ Saved {len(df)} records to sba_companies.csv")
    else:
        print("⚠️ No data scraped.")
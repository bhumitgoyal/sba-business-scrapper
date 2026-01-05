

# 🔍 US SMB Lead Scraper (SBA + Website Social Extractor)

A free, automated tool to discover **US-based small and medium businesses (SMBs)** that are hard to find online — directly from **official SBA listings**, enriched with **websites and social media handles**.

Built to eliminate hours of manual lead research during internships, marketing, and outreach work.

---

## ✨ What This Tool Does

Given **just an industry name**, the program:

1. Scrapes verified business listings from **sba.gov**
2. Finds **US SMBs that don’t rank well on Google**
3. Automatically visits each business website
4. Extracts:

   * Website
   * Industry
   * Instagram
   * Facebook
   * LinkedIn
5. Outputs a **clean, structured Excel file** ready for use

---

## 🚀 Use Cases

* 📢 Marketing campaigns
* 🎯 Lead generation
* 🤝 Outreach for custom services
* 📊 Market & competitor research

No random directories.
No copy-pasting into Excel.
No paid tools.

---

## 📁 Project Structure

```
.
├── first.py      # Scrapes US businesses from SBA (industry-based)
├── second2.py    # Visits company websites & extracts social media links
├── third.py      # Data cleaning & Excel export
└── output.xlsx   # Final generated leads file
```

---

## 🛠️ Tech Stack

* Python 3.9+
* Selenium
* BeautifulSoup
* Pandas
* WebDriver Manager (Chrome)

---

## 📦 Installation

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```

### 2️⃣ Create a Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

> If `requirements.txt` is missing:

```bash
pip install selenium pandas beautifulsoup4 webdriver-manager
```

---

## ▶️ How to Use

### Step 1: Run the SBA Scraper

```bash
python first.py
```

* Enter an **industry name** when prompted
  Example:

  ```
  Wood Supplies
  ```
* This fetches verified US businesses from SBA listings.

---

### Step 2: Extract Websites & Social Media

```bash
python second2.py
```

* Automatically visits each business website
* Extracts Instagram, Facebook, and LinkedIn links (if available)

---

### Step 3: Generate Final Excel File

```bash
python third.py
```

* Produces a clean `.xlsx` file with structured data
* Ready for marketing or outreach

---

## 📊 Output Format

The final Excel file contains:

| Business Name | Industry | Website | Instagram | Facebook | LinkedIn |
| ------------- | -------- | ------- | --------- | -------- | -------- |

---

## ⚠️ Notes & Best Practices

* Uses **official SBA listings**, not random scraping
* Chrome browser opens during execution (can be made headless)
* Some websites may not have social links — those fields remain empty
* Internet connection required

---

## 🔐 Legal & Ethical Use

* Data is collected from **publicly available sources**
* Intended for **research, marketing, and outreach**
* Please respect platform terms when using extracted data

---

## 💡 Why I Built This

What started as a repetitive internship task turned into an automation that:

* Saves **hours of manual work**
* Finds **hidden US SMBs**
* Makes lead generation fast, clean, and free

If this helps even one person work smarter — it’s worth sharing.

---

## 🔗 GitHub Repo

👉 **[Add GitHub link here]**


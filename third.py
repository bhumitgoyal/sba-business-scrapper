from flask import Flask, request, render_template_string, send_file
import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import io

app = Flask(__name__)

# === Regex patterns ===
patterns = {
    "Instagram_URLs": re.compile(r"https?://(www\.)?instagram\.com/[A-Za-z0-9_.\-/?=&]+"),
    "LinkedIn_URLs": re.compile(r"https?://(www\.)?linkedin\.com/[A-Za-z0-9_.\-/?=&]+"),
    "Facebook_URLs": re.compile(r"https?://(www\.)?facebook\.com/[A-Za-z0-9_.\-/?=&]+"),
}

# === HTML Interface ===
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Social Media Scraper</title>
    <style>
        body { font-family: Arial, sans-serif; text-align: center; background: #f8f9fa; margin-top: 60px; }
        .container { background: white; padding: 40px; border-radius: 12px; width: 50%; margin: auto;
                     box-shadow: 0 2px 12px rgba(0,0,0,0.1); }
        input[type=file] { margin: 20px 0; }
        button { background-color: #007bff; color: white; border: none; padding: 10px 20px;
                 cursor: pointer; border-radius: 6px; }
        button:hover { background-color: #0056b3; }
    </style>
</head>
<body>
<div class="container">
    <h2>📄 Social Media Link Scraper</h2>
    <p>Upload an Excel file (.xlsx) containing a "Website" column</p>
    <form method="POST" enctype="multipart/form-data">
        <input type="file" name="file" accept=".xlsx" required>
        <br><br>
        <button type="submit">Upload & Scrape</button>
    </form>
    {% if download_ready %}
        <hr>
        <h3>✅ Scraping Completed!</h3>
        <form action="/download" method="get">
            <button type="submit">Download Updated File</button>
        </form>
    {% endif %}
</div>
</body>
</html>
"""

# store the output file in memory (global cache for download)
processed_output = None


def scrape_social_links(df, column_name="website"):
    """Scrape Instagram, LinkedIn, Facebook URLs from given websites."""
    for col in patterns.keys():
        df[col] = ""

    for index, row in df.iterrows():
        website = str(row[column_name]).strip()
        if not website or not website.startswith("http"):
            continue

        print(f"🔍 Scanning: {website}")
        try:
            response = requests.get(website, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                links = [a.get("href") for a in soup.find_all("a", href=True)]
                for col, pattern in patterns.items():
                    matched_links = [l for l in links if pattern.search(l)]
                    if matched_links:
                        df.at[index, col] = ", ".join(set(matched_links))
                    else:
                        df.at[index, col] = "No link found"
            else:
                for col in patterns.keys():
                    df.at[index, col] = f"Failed"
        except Exception as e:
            for col in patterns.keys():
                df.at[index, col] = f"Error"

    return df


@app.route("/", methods=["GET", "POST"])
def index():
    global processed_output
    if request.method == "POST":
        file = request.files["file"]
        if not file:
            return render_template_string(HTML_TEMPLATE, download_ready=False)

        df = pd.read_excel(file)
        df = scrape_social_links(df)

        # Save result in memory (BytesIO)
        output = io.BytesIO()
        df.to_excel(output, index=False)
        output.seek(0)

        processed_output = output  # cache for download
        return render_template_string(HTML_TEMPLATE, download_ready=True)

    return render_template_string(HTML_TEMPLATE, download_ready=False)


@app.route("/download")
def download():
    global processed_output
    if processed_output is None:
        return "No file processed yet. Please upload a file first.", 400

    return send_file(
        processed_output,
        as_attachment=True,
        download_name="websites_with_socials.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)

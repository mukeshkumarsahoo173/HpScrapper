import time
import csv
import re
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

URL = "https://support.hp.com/in-en/drivers/hp-elitebook-650-15.6-inch-g10-notebook-pc/model/2101595175?sku=8X9A0ESR"
OUTPUT_CSV = "hp_drivers_filtered.csv"

# ---------------- Chrome Options ----------------
options = webdriver.ChromeOptions()
options.add_argument("--start-maximized")
# options.add_argument("--headless=new")  # Uncomment for headless
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--log-level=3")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

try:
    driver.get(URL)
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    # ---------------- Accept cookies ----------------
    try:
        cookie_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler"))
        )
        driver.execute_script("arguments[0].click();", cookie_btn)
        print("✅ Accepted cookies")
    except:
        print("No cookie banner found")

    # ---------------- Select OS ----------------
    os_dropdown = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "os")))
    driver.execute_script("arguments[0].click();", os_dropdown)
    windows_os = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'dropdown-item') and text()='Windows 11']"))
    )
    driver.execute_script("arguments[0].click();", windows_os)
    time.sleep(0.5)

    # ---------------- Select OS Version ----------------
    version_dropdown = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "version")))
    driver.execute_script("arguments[0].click();", version_dropdown)
    windows_version = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(@class,'version-item') and text()='Windows 11']"))
    )
    driver.execute_script("arguments[0].click();", windows_version)
    time.sleep(0.5)

    # ---------------- Click Submit ----------------
    submit_btn = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.ID, "Windows_11_submit")))
    driver.execute_script("arguments[0].click();", submit_btn)
    time.sleep(3)

    # ---------------- Expand all rows ----------------
    expanded_buttons = set()
    while True:
        bullet_links = driver.find_elements(By.CSS_SELECTOR, "a.menu-item-bullet.icon-dwn")
        all_clickables = [el for el in bullet_links if el not in expanded_buttons]
        if not all_clickables:
            break
        for btn in all_clickables:
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", btn)
            try:
                driver.execute_script("arguments[0].click();", btn)
                expanded_buttons.add(btn)
            except:
                continue
            time.sleep(0.1)
        driver.execute_script("window.scrollBy(0, 500);")
        time.sleep(0.2)

    # ---------------- Parse page ----------------
    soup = BeautifulSoup(driver.page_source, "html.parser")
    results = []

    for div in soup.select("div.menu-item-subheader"):
        file_name = div.get_text(strip=True)  # get all text inside div
        version_text = ""
        parent_row = div.find_parent()
        if parent_row:
            data_div = parent_row.select_one("div.data_value")
            if data_div:
                version_text = data_div.get_text(strip=True)

        if file_name and version_text:
            results.append([file_name, version_text])

    # ---------------- Filter by keywords only ----------------
   # Whole-word patterns
    intel_re = re.compile(r"\bIntel\b", re.IGNORECASE)
    others_re = re.compile(r"\b(Driver|Wi-Fi|audio|graphics|bluetooth)\b", re.IGNORECASE)

    filtered_results = []
    for fname, ver in results:
    # Only keep rows that have Intel AND at least one of the other keywords
        if intel_re.search(fname) and others_re.search(fname):
            filtered_results.append([fname, ver])

    # ---------------- Print filtered filenames ----------------
    print("Filtered filenames:")
    for fname, ver in filtered_results:
        print(fname)

    # ---------------- Save CSV ----------------
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["File Name", "Version"])
        writer.writerows(filtered_results)

    print(f"✅ Filtered HP drivers saved to {OUTPUT_CSV} ({len(filtered_results)} rows)")

finally:
    driver.quit()
    print("Browser closed.")
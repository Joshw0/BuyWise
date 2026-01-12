from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..utils.driver import get_optimized_driver
import time


def fetch_myntra_product(url):
    product = {"site":"Myntra","name":None,"price":None,"image":None,"specifications":[],"reviews":[]}
    driver = get_optimized_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(url)
        time.sleep(3)

        # ---------------- Name ----------------
        try:
            name_elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR,"h1.pdp-title"))
            )
            product["name"] = name_elem.text.strip()
        except:
            product["name"] = "Product Name Not Found"

        # ---------------- Price ----------------
        try:
            price_elem = driver.find_element(By.CSS_SELECTOR,"span.pdp-price")
            product["price"] = price_elem.text.strip()
        except:
            product["price"] = "Price Not Available"

        # ---------------- Image ----------------
        try:
            img_elem = driver.find_element(By.CSS_SELECTOR,"img.pdp-image")
            product["image"] = img_elem.get_attribute("src")
        except:
            product["image"] = None

        # ---------------- Specifications ----------------
        specs = []
        try:
            bullets = driver.find_elements(By.CSS_SELECTOR,"div.pdp-description-list li")
            for b in bullets:
                specs.append(b.text.strip())
        except:
            pass
        product["specifications"] = specs if specs else ["No specifications available"]

        # ---------------- Reviews ----------------
        # Myntra reviews require login, so skip for now
        product["reviews"] = []

    finally:
        driver.quit()

    return product

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..utils.driver import get_optimized_driver
import time


def fetch_jiomart_product(url):
    product = {"site":"JioMart","name":None,"price":None,"image":None,"specifications":[],"reviews":[]}
    driver = get_optimized_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(url)
        time.sleep(3)

        # ---------------- Name ----------------
        try:
            name_elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR,"h1.prod-title"))
            )
            product["name"] = name_elem.text.strip()
        except:
            product["name"] = "Product Name Not Found"

        # ---------------- Price ----------------
        try:
            price_elem = driver.find_element(By.CSS_SELECTOR,"span.final-price")
            product["price"] = price_elem.text.strip()
        except:
            product["price"] = "Price Not Available"

        # ---------------- Image ----------------
        try:
            img_elem = driver.find_element(By.CSS_SELECTOR,"div.prod-image img")
            product["image"] = img_elem.get_attribute("src")
        except:
            product["image"] = None

        # ---------------- Specifications ----------------
        specs = []
        try:
            items = driver.find_elements(By.CSS_SELECTOR,"div.prod-specs li")
            for i in items:
                specs.append(i.text.strip())
        except:
            pass
        product["specifications"] = specs if specs else ["No specifications available"]

        # ---------------- Reviews ----------------
        # JioMart reviews limited
        product["reviews"] = []

    finally:
        driver.quit()

    return product

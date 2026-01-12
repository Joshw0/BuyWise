from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..utils.driver import get_optimized_driver
import time

def fetch_meesho_product(url):
    product = {"site":"Meesho","name":None,"price":None,"image":None,"specifications":[],"reviews":[]}
    driver = get_optimized_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(url)
        time.sleep(3)

        # ---------------- Name ----------------
        try:
            name_elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR,"h1._3fS4C"))
            )
            product["name"] = name_elem.text.strip()
        except:
            product["name"] = "Product Name Not Found"

        # ---------------- Price ----------------
        try:
            price_elem = driver.find_element(By.CSS_SELECTOR,"span._1V3wP")
            product["price"] = price_elem.text.strip()
        except:
            product["price"] = "Price Not Available"

        # ---------------- Image ----------------
        try:
            img_elem = driver.find_element(By.CSS_SELECTOR,"img._2r_T1")
            product["image"] = img_elem.get_attribute("src")
        except:
            product["image"] = None

        # ---------------- Specifications ----------------
        specs = []
        try:
            bullets = driver.find_elements(By.CSS_SELECTOR,"div._3ZgQn li")
            for b in bullets:
                specs.append(b.text.strip())
        except:
            pass
        product["specifications"] = specs if specs else ["No specifications available"]

        # ---------------- Reviews ----------------
        # Meesho has limited review info
        product["reviews"] = []  # Could be added later if needed

    finally:
        driver.quit()

    return product

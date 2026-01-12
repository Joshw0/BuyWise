from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..utils.driver import get_optimized_driver
import time

def fetch_flipkart_product(url):
    product = {"site":"Flipkart","name":None,"price":None,"image":None,"specifications":[],"reviews":[]}
    driver = get_optimized_driver()
    wait = WebDriverWait(driver, 15)

    try:
        driver.get(url)
        time.sleep(2)

        # ---------------- Name ----------------
        try:
            name_elem = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "span.B_NuCI"))
            )
            product["name"] = name_elem.text.strip()
        except:
            product["name"] = "Product Name Not Found"

        # ---------------- Price ----------------
        try:
            price_elem = driver.find_element(By.CSS_SELECTOR,"div._30jeq3._16Jk6d")
            product["price"] = price_elem.text.strip()
        except:
            product["price"] = "Price Not Available"

        # ---------------- Image ----------------
        try:
            img_elem = driver.find_element(By.CSS_SELECTOR,"div.CXW8mj img")
            img = img_elem.get_attribute("src") or img_elem.get_attribute("data-src")
            product["image"] = img
        except:
            product["image"] = None

        # ---------------- Specifications ----------------
        specs = []
        try:
            rows = driver.find_elements(By.CSS_SELECTOR,"table._14cfVK tr")
            for row in rows:
                tds = row.find_elements(By.TAG_NAME,"td")
                if len(tds)>=2:
                    specs.append(f"{tds[0].text.strip()}: {tds[1].text.strip()}")
        except:
            pass
        product["specifications"] = specs[:10] if specs else ["No specifications available"]

        # ---------------- Reviews ----------------
        reviews = []
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/1.5);")
            time.sleep(2)
            rev_blocks = driver.find_elements(By.CSS_SELECTOR,"div._27M-vq")
            for r in rev_blocks[:5]:
                reviews.append(r.text.strip())
        except:
            pass
        product["reviews"] = reviews

    finally:
        driver.quit()

    return product

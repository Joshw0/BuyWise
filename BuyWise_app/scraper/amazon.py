
import re
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ..utils.driver import get_optimized_driver


def fetch_amazon_product(url):
    product = {
        "site": "Amazon",
        "name": None,
        "price": None,
        "image": None,
        "specifications": [],
        "reviews": []
    }

    driver = get_optimized_driver()
    wait = WebDriverWait(driver, 20)

    try:
        driver.get(url)

        # ---------------- NAME ----------------
        try:
            product["name"] = wait.until(
                EC.presence_of_element_located((By.ID, "productTitle"))
            ).text.strip()
        except:
            product["name"] = "Product Name Not Found"

        # ---------------- PRICE (FIXED) ----------------
        price = None

        try:
            # MOST RELIABLE (2025)
            price = driver.find_element(
                By.CSS_SELECTOR,
                "span.a-price span.a-offscreen"
            ).get_attribute("innerText").strip()
        except:
            pass

        if not price:
            try:
                # Alternate layout
                whole = driver.find_element(By.CLASS_NAME, "a-price-whole").text
                fraction = driver.find_element(By.CLASS_NAME, "a-price-fraction").text
                price = f"₹{whole}{fraction}"
            except:
                pass

        # ❌ REMOVE REGEX FALLBACK COMPLETELY
        product["price"] = price if price else "Price Not Available"

        # ---------------- IMAGE ----------------
        try:
            img = driver.find_element(By.ID, "landingImage")
            product["image"] = img.get_attribute("src")
        except:
            product["image"] = None

        # ---------------- SPECIFICATIONS ----------------
        specs = []

        try:
            rows = driver.find_elements(
                By.CSS_SELECTOR,
                "#productDetails_techSpec_section_1 tr"
            )
            for row in rows:
                th = row.find_element(By.TAG_NAME, "th").text.strip()
                td = row.find_element(By.TAG_NAME, "td").text.strip()
                specs.append(f"{th}: {td}")
        except:
            pass

        if not specs:
            try:
                bullets = driver.find_elements(
                    By.CSS_SELECTOR,
                    "#feature-bullets li span"
                )
                for b in bullets:
                    if b.text.strip():
                        specs.append(b.text.strip())
            except:
                pass

        product["specifications"] = specs[:10] if specs else ["No specifications available"]

        # ---------------- REVIEWS (FIXED) ----------------
        try:
            # Scroll to reviews section
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/1.8);")

            review_blocks = wait.until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "div[data-hook='review']")
                )
            )

            for r in review_blocks[:5]:
                try:
                    text = r.find_element(
                        By.CSS_SELECTOR,
                        "span[data-hook='review-body']"
                    ).text.strip()
                    if text:
                        product["reviews"].append(text)
                except:
                    continue

        except:
            product["reviews"] = []

    except Exception as e:
        print("Amazon scrape error:", e)

    finally:
        driver.quit()

    return product

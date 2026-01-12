import urllib.parse
from selenium.webdriver.common.by import By
from ..utils.driver import get_optimized_driver
import time

def search_products(site, keywords, max_results=3):
    driver = get_optimized_driver()
    products = []
    try:
        query = "+".join(keywords)

        # ---------------- AMAZON ----------------
        if site == "Amazon":
            url = f"https://www.amazon.in/s?k={query}"
            driver.get(url)
            time.sleep(2)
            items = driver.find_elements(By.CSS_SELECTOR, "[data-component-type='s-search-result']")[:max_results]
            for item in items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, "h2 a span").text.strip()
                except:
                    title = "Product"
                try:
                    price = item.find_element(By.CSS_SELECTOR, "span.a-price span.a-offscreen").text.strip()
                except:
                    price = "Price Not Available"
                try:
                    img = item.find_element(By.CSS_SELECTOR, "img.s-image").get_attribute("src")
                except:
                    img = None
                try:
                    link = item.find_element(By.CSS_SELECTOR, "h2 a").get_attribute("href")
                except:
                    link = None

                products.append({
                    "name": title,
                    "price": price,
                    "image": img,
                    "url": link,
                    "site": "Amazon"
                })

        # ---------------- FLIPKART ----------------
        elif site == "Flipkart":
            url = f"https://www.flipkart.com/search?q={query}"
            driver.get(url)
            time.sleep(2)
            items = driver.find_elements(By.CSS_SELECTOR, "a.s1Q9rs")[:max_results]  # Corrected selector
            for item in items:
                try:
                    title = item.get_attribute("title") or "Product"
                    href = item.get_attribute("href")
                    img_elem = item.find_element(By.XPATH, "..//div/img")
                    img = img_elem.get_attribute("src") or img_elem.get_attribute("data-src")
                    products.append({
                        "name": title,
                        "price": "Check on Flipkart",
                        "image": img,
                        "url": href,
                        "site": "Flipkart"
                    })
                except:
                    continue

        # ---------------- MYNTRA ----------------
        elif site == "Myntra":
            url = f"https://www.myntra.com/{query}"
            driver.get(url)
            time.sleep(2)
            items = driver.find_elements(By.CSS_SELECTOR, "li.product-base")[:max_results]
            for item in items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, "h3, h4").text.strip()
                except:
                    title = "Product"
                try:
                    price = item.find_element(By.CSS_SELECTOR, ".product-discountedPrice").text.strip()
                except:
                    price = "Price Not Available"
                try:
                    img = item.find_element(By.TAG_NAME, "img").get_attribute("src")
                except:
                    img = None
                try:
                    link = item.find_element(By.TAG_NAME, "a").get_attribute("href")
                    if link.startswith("/"):
                        link = f"https://www.myntra.com{link}"
                except:
                    link = None

                products.append({
                    "name": title,
                    "price": price,
                    "image": img,
                    "url": link,
                    "site": "Myntra"
                })

        # ---------------- MEESHO ----------------
        elif site == "Meesho":
            url = f"https://www.meesho.com/{query}"
            driver.get(url)
            time.sleep(2)
            items = driver.find_elements(By.CSS_SELECTOR, "div._1ehL5")[:max_results]
            for item in items:
                try:
                    title = item.find_element(By.CSS_SELECTOR, "h4._2W8eG").text.strip()
                except:
                    title = "Product"
                try:
                    price = item.find_element(By.CSS_SELECTOR, "span._1V3wP").text.strip()
                except:
                    price = "Price Not Available"
                try:
                    img = item.find_element(By.TAG_NAME, "img").get_attribute("src")
                except:
                    img = None
                try:
                    link = item.find_element(By.TAG_NAME, "a").get_attribute("href")
                except:
                    link = None

                products.append({
                    "name": title,
                    "price": price,
                    "image": img,
                    "url": link,
                    "site": "Meesho"
                })

        # ---------------- JIOMART ----------------
        elif site == "JioMart":
            url = f"https://www.jiomart.com/search/{query}"
            driver.get(url)
            time.sleep(2)
            items = driver.find_elements(By.CSS_SELECTOR, "a[href*='/p/']")[:max_results]
            for item in items:
                try:
                    title = item.text.strip() or "Product"
                except:
                    title = "Product"
                try:
                    link = item.get_attribute("href")
                except:
                    link = None
                try:
                    img = item.find_element(By.TAG_NAME, "img").get_attribute("src")
                except:
                    img = None
                try:
                    price = "Check on JioMart"
                except:
                    price = "Price Not Available"

                products.append({
                    "name": title,
                    "price": price,
                    "image": img,
                    "url": link,
                    "site": "JioMart"
                })

    finally:
        driver.quit()

    # ---------------- Filter by keywords ----------------
    filtered = []
    for p in products:
        t = p["name"].lower()
        if any(k.lower() in t for k in keywords):
            filtered.append(p)

    return filtered[:max_results]

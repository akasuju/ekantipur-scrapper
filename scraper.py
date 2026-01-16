from playwright.sync_api import sync_playwright
import json

ENTERTAINMENT_URL = "https://ekantipur.com/entertainment"
CARTOON_URL       = "https://ekantipur.com/cartoon"

def scrape_ekantipur():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

       
        # --------------------------
        page.goto(ENTERTAINMENT_URL, wait_until="domcontentloaded", timeout=60000)
        try:
            page.wait_for_selector("article, .news-item, .article", timeout=7000)
        except Exception:
            pass

        article_elements = page.query_selector_all("article, .news-item, .article")[:5]
        entertainment_news = []

        for el in article_elements:
            # Title
            title_el = el.query_selector("h1, h2, h3, .title")
            title = title_el.inner_text().strip() if title_el else None

            # Image
            img_el = el.query_selector("img")
            image_url = img_el.get_attribute("src") if img_el else None

            # Category (fallback to मनोरञ्जन if not found)
            category_el = el.query_selector(".category, [class*='cat']")
            category = category_el.inner_text().strip() if category_el else "मनोरञ्जन"

            # Author (explicitly set None if missing)
            author_el = el.query_selector(".author, [class*='author'], .byline")
            author = author_el.inner_text().strip() if author_el else None

            entertainment_news.append({
                "title": title,
                "image_url": image_url,
                "category": category,
                "author": author  # will be None if missing
            })

        # --------------------------
        # --------------------------
        page.goto(CARTOON_URL, wait_until="domcontentloaded", timeout=60000)
        try:
            page.wait_for_selector("img, .cartoon", timeout=5000)
        except Exception:
            pass

        cartoon_img = page.query_selector("img")
        cartoon_title = page.title()
        cartoon_author_el = page.query_selector(".author, [class*='author']")
        cartoon_author = cartoon_author_el.inner_text().strip() if cartoon_author_el else None

        cartoon_of_the_day = {
            "title": cartoon_title,
            "image_url": cartoon_img.get_attribute("src") if cartoon_img else None,
            "author": cartoon_author  #set null if missing
        }

        browser.close()

        return {
            "entertainment_news": entertainment_news,
            "cartoon_of_the_day": cartoon_of_the_day
        }

def save_to_json(data, filename="output.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    data = scrape_ekantipur()
    save_to_json(data)
    print("Scraping done! Output saved to output.json")

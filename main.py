from playwright.sync_api import sync_playwright
import json

ENTERTAINMENT_URL = "https://ekantipur.com/entertainment"
CARTOON_URL       = "https://ekantipur.com/cartoon"

def run_scraper():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page    = browser.new_page()

        # 1) Scrape Entertainment
        articles = scrape_entertainment(page)

        #  2) Scrape latest cartoon
        cartoon  = scrape_cartoon(page)

        browser.close()

        return {"articles": articles, "cartoon": cartoon}

def scrape_entertainment(page):
    page.goto(ENTERTAINMENT_URL, wait_until="domcontentloaded", timeout=60000)

    # wait for article items to appear
    try:
        page.wait_for_selector("article, .news-item, .article", timeout=7000)
    except:
        pass

    # get first 5
    items = page.query_selector_all("article, .news-item, .article")[:5]
    result = []

    for itm in items:
        title_el = itm.query_selector("h1, h2, h3, .title")        
        link_el  = itm.query_selector("a")
        author_el = itm.query_selector(".author, [class*='author'], .byline")
        title = title_el.inner_text().strip() if title_el else None
        link  = link_el.get_attribute("href") if link_el else None
        image = None

        # get image if exists
        img_el = itm.query_selector("img")
        if img_el:
            image = img_el.get_attribute("src")

        result.append({
            "title": title,
            "link":  link,
            "image": image,
            "author": author_el.inner_text().strip() if author_el else None
        })

    return result

def scrape_cartoon(page):
    page.goto(CARTOON_URL, wait_until="domcontentloaded", timeout=60000)

    # wait for any graphic item
    try:
        page.wait_for_selector("img, .cartoon", timeout=5000)
    except:
        pass

    # find first cartoon image
    img = page.query_selector("img")
    author_el = page.query_selector(".author, [class*='author']")
    title_text = page.title()

    cartoon_item = {
        "title": title_text,
        "image": img.get_attribute("src") if img else None,
        "author": author_el.inner_text().strip() if author_el else None
    }

    return cartoon_item

def save_output(data, filename="output.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    data = run_scraper()
    save_output(data)
    print("Scraped articles:", len(data["articles"]))
    print("Cartoon:", data["cartoon"])
    # Print the cartoon output with pretty formatting
    print(json.dumps(data["cartoon"], indent=2, ensure_ascii=False))
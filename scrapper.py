import requests
import time
from bs4 import BeautifulSoup
import csv

BASE_URL = "http://books.toscrape.com/catalogue"


def get(url):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response
    except (requests.exceptions.RequestException, requests.ConnectionError) as e:
        print(f"Error: {e}")
        return


def get_page_book_data(n):
    response = get(f"{BASE_URL}/page-{n}.html")

    soup = BeautifulSoup(response.text, "html.parser")
    cards = soup.find_all("article", class_="product_pod")

    books = []
    for card in cards:
        title = card.find("h3").find("a")["title"]
        price = card.find("p", class_="price_color").text
        availability = card.find("p", class_="instock availability").text.strip()

        if not all((title, price, availability)):
            print("Missing data")
            continue
        books.append([title, price[1:], availability])

    return books


def get_total_pages():
    """Dynamically determines how many pages exist."""
    response = get(f"{BASE_URL}/page-1.html")
    if not response:
        return 1

    soup = BeautifulSoup(response.text, "html.parser")
    try:
        pager_text = (
            soup.find("ul", class_="pager").find("li", class_="current").text.strip()
        )
        return int(pager_text.split(" ")[-1])
    except AttributeError:
        return 1


csv_output = [["Title", "Price", "Availability"]]
pages_amount = get_total_pages()
pages_counter = 0
for i in range(1, pages_amount + 1):
    book_data = get_page_book_data(i)
    print(len(book_data), "books found")
    pages_counter += 1
    csv_output.extend(book_data)
    time.sleep(1)


print(f"Done, {pages_counter} pages processed")


with open("books.csv", "w") as csvFile:
    writer = csv.writer(csvFile)
    writer.writerows(csv_output)

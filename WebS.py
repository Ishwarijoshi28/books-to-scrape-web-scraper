# Webscrapping Static Website 
#  WEB SCRAPING — STATIC WEBSITE
#  Target  : http://books.toscrape.com (legal practice site)
#  Goal    : Scrape book titles, prices, ratings, availability
#  Tools   : requests + BeautifulSoup


import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import time

BASE_URL = "http://books.toscrape.com/catalogue/"

RATING_MAP = {
    'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5
}

def scrape_page(url):
    response = requests.get(url, timeout=10) #raw data into text format
    # Fix encoding issues that sometimes mangle currency characters in Python/Windows
    response.encoding = response.apparent_encoding 
    
    soup     = BeautifulSoup(response.text, 'html.parser') #raw data into structued format
    books    = soup.find_all('article', class_='product_pod')
    page_data = []

    for book in books:
        title  = book.h3.a['title']
        
        # FIX: Clean the price string by removing the currency symbol explicitly
        price_text = book.find('p', class_='price_color').text
        price_cleaned = price_text.replace('£', '').strip()
        price  = float(price_cleaned)
        
        rating = RATING_MAP.get(book.p['class'][1], 0)
        avail  = book.find('p', class_='instock availability').text.strip()
        page_data.append({
            'Title':        title,
            'Price_GBP':    price,
            'Rating':       rating,
            'Availability': avail
        })

    next_btn = soup.find('li', class_='next')
    
    # FIX: Robust pagination URL construction
    if next_btn:
        next_href = next_btn.a['href']
        if "catalogue/" in next_href:
            next_url = "http://books.toscrape.com/" + next_href
        else:
            next_url = BASE_URL + next_href
    else:
        next_url = None
        
    return page_data, next_url

print("=" * 60)
print("SCRAPING BOOKS.TOSCRAPE.COM")
print("=" * 60)

all_books  = []
current_url = "http://books.toscrape.com/catalogue/page-1.html"
page_count  = 0
max_pages   = 5

while current_url and page_count < max_pages:
    page_count += 1
    print(f"Scraping page {page_count}...")
    data, current_url = scrape_page(current_url)
    all_books.extend(data)
    time.sleep(1)

df = pd.DataFrame(all_books)
df.to_csv('books_scraped.csv', index=False)

print(f"\nTotal books scraped : {len(df)}")
print(f"Pages scraped       : {page_count}")
print(f"\nFirst 5 books:")
print(df.head())
print(f"\nBasic Statistics:")
print(df[['Price_GBP', 'Rating']].describe().round(2))

print(f"\nAverage price by rating:")
print(df.groupby('Rating')['Price_GBP'].mean().round(2))

fig, axes = plt.subplots(1, 3, figsize=(15, 5))
fig.suptitle("Books Scraped from books.toscrape.com",
             fontsize=13, fontweight='bold')

axes[0].hist(df['Price_GBP'], bins=15, color='#3B82F6', edgecolor='white')
axes[0].set_title("Price Distribution")
axes[0].set_xlabel("Price (£)")
axes[0].set_ylabel("Number of Books")

rating_counts = df['Rating'].value_counts().sort_index()
axes[1].bar(rating_counts.index, rating_counts.values,
            color=['#EF4444','#F97316','#EAB308','#22C55E','#3B82F6'],
            edgecolor='white')
axes[1].set_title("Books by Star Rating")
axes[1].set_xlabel("Rating (Stars)")
axes[1].set_ylabel("Count")

avg_price = df.groupby('Rating')['Price_GBP'].mean()
axes[2].plot(avg_price.index, avg_price.values,
             marker='o', color='#A855F7', linewidth=2, markersize=8)
axes[2].set_title("Avg Price vs Rating")
axes[2].set_xlabel("Rating")
axes[2].set_ylabel("Avg Price (£)")
axes[2].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('books_analysis.png', dpi=150)
plt.show()

print("\n✅ Data saved to books_scraped.csv")
print("✅ Chart saved to books_analysis.png")

print("\n" + "=" * 60)
print("FINDINGS")
print("=" * 60)
cheapest = df.nsmallest(1, 'Price_GBP').iloc[0]
costliest = df.nlargest(1, 'Price_GBP').iloc[0]
top_rated = df[df['Rating']==5]

print(f"""
Total books collected : {len(df)} books from {page_count} pages
Price range           : £{df['Price_GBP'].min()} to £{df['Price_GBP'].max()}
Average price         : £{df['Price_GBP'].mean():.2f}
Cheapest book         : '{cheapest['Title'][:40]}' at £{cheapest['Price_GBP']}
Costliest book        : '{costliest['Title'][:40]}' at £{costliest['Price_GBP']}
5-star books          : {len(top_rated)} books
Average price (5-star): £{top_rated['Price_GBP'].mean():.2f}
""")
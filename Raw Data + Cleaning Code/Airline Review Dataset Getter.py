from bs4 import BeautifulSoup
import requests
import pandas as pd
import unicodedata

print("Running...")

airline_names = []
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 6.3; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/80.0.3987.162 Safari/537.36"
}

print("Scrapping...")
#scraping names of all airlines
airlineNumber=0
for letter in range(ord('A'), ord('Z') + 1):
    airlineNumber+=1
    print(airlineNumber)
    l = chr(letter)
    url = f"https://www.airlinequality.com/review-pages/a-z-airline-reviews/#a2z-ldr-{l}"
    html_text = requests.get(url, headers=headers).text
    soup = BeautifulSoup(html_text, "lxml")
    uri = f"a2z-ldr-{l}"
    container = soup.find("div", {"id":uri})
    for items in container.find_all("li"):
        airline_names.append(items.text)

print("getting names...")
# to convert names of airlines into url
start = "https://www.airlinequality.com/airline-reviews/"
end = "?sortby=post_date%3ADesc&pagesize=100"
airline_url = []
for items in airline_names:
    #converting names to lower case
    items = items.lower()
    # Replace special characters with their ASCII equivalents
    items = unicodedata.normalize('NFKD', items).encode('ASCII', 'ignore').decode('utf-8')
    # Replacing space with hypen
    items = items.replace(" ", "-")
    #creating URL
    airline_url.append(start + items + "/"+end)

df_airline = pd.DataFrame({"Name":airline_names,"Links":airline_url})

columns = ["Aircraft","Type Of Traveller","Seat Type","Route","Date Flown","Seat Comfort","Cabin Staff Service","Food & Beverages","Ground Service","Inflight Entertainment","Wifi & Connectivity","Value For Money","Recommended"]
df_columns = ["Airline Name","Overall_Rating","Review_Title","Review Date","Verified","Review","Aircraft","Type Of Traveller","Seat Type","Route","Date Flown","Seat Comfort","Cabin Staff Service","Food & Beverages","Ground Service","Inflight Entertainment","Wifi & Connectivity","Value For Money","Recommended"]

print("getting reviews...")
reviews = []
rc=0
for index,row in df_airline.iterrows():
    #rc+=1
    #print(rc)
    html = requests.get(row['Links'], headers=headers).text
    bs = BeautifulSoup(html, "html.parser")
    container = bs.find("article", {"class": "comp comp_reviews-airline querylist position-content"})
    if container:
        for items in container.find_all("article"):
            verified = False
            rating = items.find("div", {"class": "rating-10"})
            if rating:
                rating_text = rating.text.strip()
                rating_value = rating_text.split('/')[0]
                rating = rating_value.strip()
            else:
                rating = None
            #print(rating)

            title = items.find("h2")
            if title:
                title = title.text
            else:
                title = None

            time = items.find("h3").find("time")
            if time:
                time = time.text
            else:
                time = None
                
            text_div = items.find("div", {"class": "text_content"})
            if text_div is None:
                continue  # a handful of reviews have no body text, skip them
            text = text_div.text.split("|")

            if len(text)==1:
                review = text[0]
            else:
                if text[0] =='✅ Trip Verified ':
                    verified = True
                review = text[1]

            table = items.find("table")
            tab = [None]*13
            if table is not None:
                for item in table.find_all("tr"):
                    i = 0
                    for td in item.find_all("td"):
                        if i == 0:
                            condition = td.text
                            if condition not in columns:
                                break  # site occasionally adds a field we don't track
                            ind = columns.index(condition)
                            i = 1
                        else:
                            #checking if its rating or not
                            if td.find("span") is None:
                                value = td.text
                                tab[ind] = value
                            #in case its rating, counting stars filled i.e starts given
                            else:
                                value = 0
                                for star in td.find_all("span", {"class": "star fill"}):
                                    value += 1
                                tab[ind] = value
            data = [row['Name'],rating, title, time, verified,review] + tab
            reviews.append(data)
        else:
            continue

print("wrapping up...")

df = pd.DataFrame(reviews, columns=df_columns)
df.to_csv("Airline_review.csv")
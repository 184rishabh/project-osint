import requests

API_KEY = "AIzaSyCrH7XTFYVnHWBM8RC5ukavclvKC7rqPY8"
SEARCH_ENGINE_ID = "c6647fc7135244904"

def google_search(query):
    url = "https://www.googleapis.com/customsearch/v1"
    
    params = {
        "key": API_KEY,
        "cx": SEARCH_ENGINE_ID,
        "q": query
    }
    
    response = requests.get(url, params=params)
    results = response.json()

    if "items" in results:
        for i, item in enumerate(results["items"], 1):
            print(f"\nResult {i}")
            print("Title:", item["title"])
            print("Link:", item["link"])
            print("Snippet:", item["snippet"])
    else:
        print("No results found.")

if __name__ == "__main__":
    query = input("Enter search query: ")
    google_search(query)


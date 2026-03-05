import requests

url = "https://api.behindtheemail.com/v1/search"

headers = {
    "Content-Type": "application/json",
    "Authorization": "BTE_9dFwhfDbLn7rWzDzK8Rjhw9fzngCH6MCw9B7PqKBhfkW"  # replace with real token
}

payload = {
    "email": "rockzthakur199809@gmail.com",   # put target email here
    "selectedProviders": ["linkedin"],
    "excludedProviders": []
}

try:
    response = requests.post(url, headers=headers, json=payload)

    print("Status Code:", response.status_code)

    # If response is JSON
    try:
        data = response.json()
        print("Response JSON:")
        print(data)
    except ValueError:
        print("Raw Response Text:")
        print(response.text)

except requests.exceptions.RequestException as e:
    print("Request failed:", e)
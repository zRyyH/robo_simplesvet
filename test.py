import requests

# URL de exemplo
url = "https://www.sofascore.com/api/v1/sport/football/scheduled-events/2025-08-22"

response = requests.get(url)
response.raise_for_status()
data = response.json()

print("GET - Primeira postagem:", data[0])

from backend.data_collection.wikipedia_client import WikipediaClient
from backend.data_collection.parser import WikipediaParser

client = WikipediaClient()

response = client.get_article("India")

article = WikipediaParser.parse(response)

print(article)
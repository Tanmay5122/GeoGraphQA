from backend.data_collection.wikipedia_client import WikipediaClient
from backend.data_collection.parser import WikipediaParser
from backend.data_collection.storage.article_storage import ArticleStorage

client = WikipediaClient()
storage = ArticleStorage()

response = client.get_article("India")

article = WikipediaParser.parse(response)

storage.save(article)

loaded = storage.load("India")

print(loaded.title)
print(storage.exists("India"))
print(storage.article_count())
print(storage.list_articles())
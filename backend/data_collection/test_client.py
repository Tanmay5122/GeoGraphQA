from pprint import pprint

from wikipedia_client import WikipediaClient

client = WikipediaClient()

article = client.get_article("India")

pprint(article)
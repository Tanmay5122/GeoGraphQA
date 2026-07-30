import requests

API = "https://en.wikipedia.org/w/api.php"


class WikipediaClient:

    def __init__(self):

        self.session = requests.Session()

        self.session.headers.update({

            "User-Agent":
            "GeoGraphQABot/1.0"

        })

    def get_article(self, title):

        params = {

            "action": "query",

            "prop": "extracts|links",

            "titles": title,

            "format": "json",

            "explaintext": True,

            "pllimit": "max"

        }

        return self.session.get(API, params=params).json()
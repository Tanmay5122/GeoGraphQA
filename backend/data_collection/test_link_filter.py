from backend.data_collection.link_filter import LinkFilter

links = [
    "India",
    "China",
    "Pakistan",
    "Category:Asia",
    "Template:Country",
    "Wikipedia:About",
    "2025",
    "ISO 9001",
    "List of countries",
    "Russia",
    "India",
]

filtered = LinkFilter.filter(links)

print(filtered)
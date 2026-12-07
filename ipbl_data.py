import urllib.request
from html.parser import HTMLParser


URL = "https://ipbl.info/"


class IPBLParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = 0
        self.text_parts = []
        self.in_row = False

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows += 1
            self.in_row = True

    def handle_endtag(self, tag):
        if tag == "tr":
            self.in_row = False

    def handle_data(self, data):
        if data.strip():
            self.text_parts.append(data.strip())


def get_ipbl_data():
    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")

    parser = IPBLParser()
    parser.feed(html)

    lines = [
        line for line in parser.text_parts
        if line.strip()
    ]

    print("Połączenie z IPBL działa.")
    print("Liczba wierszy tabeli:", parser.rows)
    print("Przykładowe dane:")

    for line in lines[:50]:
        print(line)

    return lines


if __name__ == "__main__":
    get_ipbl_data()

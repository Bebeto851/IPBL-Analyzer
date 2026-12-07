import urllib.request
from html.parser import HTMLParser

URL = "https://ipbl.info/"


class MatchParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.current_row = None
        self.current_cell = None
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
            return

        if self.skip:
            return

        if tag == "tr":
            self.current_row = []

        elif tag in ("td", "th") and self.current_row is not None:
            self.current_cell = []

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
            return

        if self.skip:
            return

        if tag in ("td", "th") and self.current_cell is not None:
            value = " ".join(" ".join(self.current_cell).split())
            self.current_row.append(value)
            self.current_cell = None

        elif tag == "tr" and self.current_row is not None:
            if self.current_row:
                self.rows.append(self.current_row)
            self.current_row = None

    def handle_data(self, data):
        if not self.skip and self.current_cell is not None:
            if data.strip():
                self.current_cell.append(data.strip())


def get_ipbl_data():
    request = urllib.request.Request(
        URL,
        headers={"User-Agent": "Mozilla/5.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")

    parser = MatchParser()
    parser.feed(html)

    matches = []

    for row in parser.rows:
        text = " | ".join(row)

        if "Prime Division" in text:
            continue

        if len(row) >= 5 and ":" in text:
            matches.append(row)

    print("Połączenie z IPBL działa.")
    print("Wiersze tabeli:", len(parser.rows))
    print("Mecze poza Prime:", len(matches))
    print("\nPRZYKŁADOWE MECZE:")

    for match in matches[:10]:
        print(" | ".join(match))

    return matches


if __name__ == "__main__":
    get_ipbl_data()

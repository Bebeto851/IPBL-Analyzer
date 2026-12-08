
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urlencode
from ipbl_analysis import analyze_match

BASE_URL = "https://ipbl.info/"
LIMIT = 50
PAGES = 5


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

def get_match_status(match):
    score = match[6].strip() if len(match) > 6 else ""

    if "●" in score:
        return "ZE ZNACZNIKIEM ●"

    return "BEZ ZNACZNIKA ●"
    
def get_ipbl_data():
    all_matches = []
    seen = set()

    for page in range(1, PAGES + 1):
        params = urlencode({"page": page, "limit": LIMIT})
        url = BASE_URL + "?" + params

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            html = response.read().decode("utf-8", errors="replace")
        with open(f"ipbl_page_{page}.html", "w", encoding="utf-8") as file:
            file.write(html)

        parser = MatchParser()
        parser.feed(html)

        page_matches = []

        for row in parser.rows:
            text = " | ".join(row)

            if "Prime Division" in text:
                continue

            if len(row) >= 7 and ":" in row[6]:
                page_matches.append(row)

        for match in page_matches:
            match_key = tuple(match)

            if match_key not in seen:
                seen.add(match_key)
                all_matches.append(match)

        print(
            f"Strona {page}: "
            f"{len(parser.rows)} wierszy, "
            f"{len(page_matches)} meczów poza Prime")
        
    marked = sum(1 for match in all_matches if get_match_status(match) == "ZE ZNACZNIKIEM ●")
    unmarked = len(all_matches) - marked

    print("\nZE ZNACZNIKIEM ●:", marked)
    print("BEZ ZNACZNIKA ●:", unmarked)
    
    print("\nANALIZA MECZÓW:")

    for match in all_matches:
        analysis = analyze_match(match)
        total_line = match[14] if len(match) > 14 else None
        over_odds = match[15] if len(match) > 15 else None
        under_odds = match[16] if len(match) > 16 else None

        if analysis:
            print(
                analysis["home_team"],
                "vs",
                analysis["away_team"],
                "| Wynik:", analysis["home_score"], ":", analysis["away_score"],
                "| Suma:", analysis["total_points"],
                "| Status:", analysis["status"],
                "| Kwarty:", analysis["played_quarters"],
                "| Zgodność kwart:", analysis["quarters_match"],
                "| Projekcja punktów:", analysis["tempo_projection"],
                "| Linia TOTAL:", total_line,
                "| Kurs OVER:", over_odds,
                "| Kurs UNDER:", under_odds,
                "| Sygnał:", analysis["signal"]
            )
    print("\nŁĄCZNIE MECZÓW POZA PRIME:", len(all_matches))
    print("\nPRZYKŁADOWE MECZE:")

    for match in all_matches:
        if get_match_status(match) == "ZE ZNACZNIKIEM ●":
            print("LICZBA KOLUMN:", len(match))
            print(" | ".join(match))
            print("-" * 50)

    return all_matches


if __name__ == "__main__":
    get_ipbl_data()

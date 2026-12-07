def analyze_match(match):
    if len(match) < 8:
        return None

    teams = match[4:6]
    score = match[6].replace("●", "").strip()
    quarters = match[7:11]

    try:
        home, away = map(int, score.split(":"))
    except ValueError:
        return None

    total = home + away

    played_quarters = []

    for quarter in quarters:
        if ":" in quarter:
            try:
                q1, q2 = map(int, quarter.split(":"))
                played_quarters.append((q1, q2))
            except ValueError:
                continue
    if "●" in match[6] and home == 0 and away == 0 and len(played_quarters) == 0:
        status = "OCZEKUJE NA ROZPOCZĘCIE"
    elif "●" in match[6] and len(played_quarters) < 4:
        status = "PRAWDOPODOBNIE LIVE"
    elif len(played_quarters) == 4 and "●" not in match[6]:
        status = "PRAWDOPODOBNIE ZAKOŃCZONY"
    else:
        status = "NIEZNANY / DO WERYFIKACJI"
    return {
        "home_team": teams[0],
        "away_team": teams[1],
        "home_score": home,
        "away_score": away,
        "total_points": total,
        "quarters": played_quarters,
        "played_quarters": len(played_quarters),
        "status": status
    }

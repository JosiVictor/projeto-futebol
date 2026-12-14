from statsbombpy import sb

partidas = sb.matches(competition_id=43, season_id=106)
print(partidas[["match_id", "match_date", "home_team", "away_team", "home_score", "away_score"]].to_string())
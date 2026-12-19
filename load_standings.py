import sqlite3

conn = sqlite3.connect('game.db')
c = conn.cursor()

# --- GENESIS ---
c.execute("DELETE FROM standings WHERE division = 'Genesis Division'")
genesis = [
    ("Genesis Division", "Group 1", 1, "Celta De Vigo", 10, 10, 4, 3, 1, 9, 6, 3, 83.3),
    ("Genesis Division", "Group 1", 2, "RC Lens", 6, 6, 2, 2, 0, 7, 3, 4, 100.0),
    ("Genesis Division", "Group 1", 3, "River Plate", 6, 6, 4, 2, 0, 9, 10, -1, 50.0),
    ("Genesis Division", "Group 1", 4, "PSV Eindhoven", 6, 6, 4, 2, 0, 7, 8, -1, 50.0),
    ("Genesis Division", "Group 1", 5, "TSG Hoffenheim", 5, 5, 3, 1, 2, 7, 6, 1, 55.6),
    ("Genesis Division", "Group 1", 6, "Torino", 4, 4, 3, 1, 1, 5, 3, 2, 44.4),
    ("Genesis Division", "Group 1", 7, "Trabzonspor", 3, 3, 1, 1, 0, 5, 1, 4, 100.0),
    ("Genesis Division", "Group 1", 8, "Benfica", 3, 3, 1, 1, 0, 3, 1, 2, 100.0),
    ("Genesis Division", "Group 1", 9, "Sporting CP", 3, 3, 1, 1, 0, 3, 2, 1, 100.0),
    ("Genesis Division", "Group 1", 10, "Inter Miami", 3, 3, 1, 0, 2, 6, 6, 0, 33.3),
    ("Genesis Division", "Group 1", 11, "Wolverhampton Wanderers", 3, 3, 1, 0, 2, 5, 7, -2, 33.3),
    ("Genesis Division", "Group 1", 12, "Al Qadsiah", 1, 1, 0, 1, 0, 4, 4, 0, 33.3),
    ("Genesis Division", "Group 1", 13, "SS Lazio", 1, 4, 0, 1, 3, 9, 14, -5, 8.3),
    ("Genesis Division", "Group 1", 14, "Newcastle United", 0, 0, 0, 0, 0, 0, 0, 0, 0.0),
    ("Genesis Division", "Group 1", 15, "Paris FC", 0, 2, 0, 0, 2, 4, 8, -4, 0.0),
    ("Genesis Division", "Group 1", 16, "Leeds United", 0, 2, 0, 0, 2, 2, 6, -4, 0.0),
]
c.executemany("INSERT INTO standings (division, group_name, place, club, points, played, wins, draws, losses, goals_for, goals_against, goal_diff, percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", genesis)

# --- ASCENDANT ---
c.execute("DELETE FROM standings WHERE division = 'Ascendant Division'")
ascendant = [
    ("Ascendant Division", "Division 2", 1, "Al Ahli", 10, 10, 4, 3, 1, 14, 5, 9, 83.3),
    ("Ascendant Division", "Division 2", 2, "Real Sociedad", 10, 10, 4, 3, 1, 12, 5, 7, 83.3),
    ("Ascendant Division", "Division 2", 3, "Stade Rennais", 8, 8, 4, 2, 2, 9, 7, 2, 66.7),
    ("Ascendant Division", "Division 2", 4, "AFC Bournemouth", 6, 6, 2, 2, 0, 6, 1, 5, 100.0),
    ("Ascendant Division", "Division 2", 5, "Bahia EC", 5, 5, 4, 1, 2, 9, 9, 0, 41.7),
    ("Ascendant Division", "Division 2", 6, "Valencia CF", 4, 4, 4, 0, 4, 10, 10, 0, 33.3),
    ("Ascendant Division", "Division 2", 7, "Como 1907", 3, 3, 3, 1, 0, 5, 8, -3, 33.3),
    ("Ascendant Division", "Division 2", 8, "Al Ittihad", 1, 1, 2, 0, 1, 3, 4, -1, 16.7),
    ("Ascendant Division", "Division 2", 9, "Buriram United", 1, 1, 4, 0, 1, 4, 12, -8, 8.3),
    ("Ascendant Division", "Division 2", 10, "AS Monaco", 0, 0, 0, 0, 0, 0, 0, 0, 0.0),
    ("Ascendant Division", "Division 2", 10, "Athletic Bilbao", 0, 0, 0, 0, 0, 0, 0, 0, 0.0),
    ("Ascendant Division", "Division 2", 10, "Beşiktaş JK", 0, 0, 0, 0, 0, 0, 0, 0, 0.0),
    ("Ascendant Division", "Division 2", 10, "Botafogo", 0, 0, 0, 0, 0, 0, 0, 0, 0.0),
    ("Ascendant Division", "Division 2", 14, "Olympique Lyonnais", 1, 1, 0, 0, 1, 3, 5, -2, 0.0),
    ("Ascendant Division", "Division 2", 15, "AFC Ajax", 1, 1, 0, 0, 1, 4, 7, -3, 0.0),
    ("Ascendant Division", "Division 2", 16, "Villarreal CF", 3, 3, 0, 0, 3, 9, 15, -6, 0.0),
]
c.executemany("INSERT INTO standings (division, group_name, place, club, points, played, wins, draws, losses, goals_for, goals_against, goal_diff, percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", ascendant)

# --- SOVEREIGN ---
c.execute("DELETE FROM standings WHERE division = 'Sovereign Division'")
sovereign = [
    ("Sovereign Division", "Division 3", 1, "AS Roma", 15, 15, 6, 5, 0, 1, 20, 7, 13, 83.3),
    ("Sovereign Division", "Division 3", 2, "Galatasaray", 13, 13, 6, 4, 1, 1, 14, 5, 9, 72.2),
    ("Sovereign Division", "Division 3", 3, "Brighton & Hove Albion", 13, 13, 6, 4, 1, 1, 16, 13, 3, 72.2),
    ("Sovereign Division", "Division 3", 4, "Aston Villa", 12, 12, 6, 4, 0, 2, 15, 7, 8, 66.7),
    ("Sovereign Division", "Division 3", 5, "Brentford", 10, 10, 6, 3, 1, 2, 11, 10, 1, 55.6),
    ("Sovereign Division", "Division 3", 6, "Borussia Dortmund", 9, 9, 5, 3, 0, 2, 9, 7, 2, 60.0),
    ("Sovereign Division", "Division 3", 7, "Sunderland", 9, 9, 6, 3, 0, 3, 13, 15, -2, 50.0),
    ("Sovereign Division", "Division 3", 8, "RB Leipzig", 8, 8, 6, 2, 2, 2, 9, 11, -2, 44.4),
    ("Sovereign Division", "Division 3", 9, "Nottingham Forest", 7, 7, 4, 2, 1, 1, 8, 7, 1, 58.3),
    ("Sovereign Division", "Division 3", 10, "Crystal Palace", 7, 7, 6, 2, 1, 3, 11, 13, -2, 38.9),
    ("Sovereign Division", "Division 3", 11, "Al Nassr", 6, 6, 5, 2, 0, 3, 9, 14, -5, 40.0),
    ("Sovereign Division", "Division 3", 12, "Fenerbahçe", 6, 6, 6, 1, 3, 2, 13, 16, -3, 33.3),
    ("Sovereign Division", "Division 3", 13, "Real Betis", 4, 4, 6, 1, 1, 4, 15, 18, -3, 22.2),
    ("Sovereign Division", "Division 3", 14, "Everton", 4, 4, 5, 1, 1, 3, 6, 10, -4, 26.7),
    ("Sovereign Division", "Division 3", 15, "Atalanta", 3, 3, 6, 1, 0, 5, 10, 16, -6, 16.7),
    ("Sovereign Division", "Division 3", 16, "Al Hilal", 3, 3, 5, 1, 0, 4, 5, 15, -10, 20.0),
]
c.executemany("INSERT INTO standings (division, group_name, place, club, points, played, wins, draws, losses, goals_for, goals_against, goal_diff, percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", sovereign)

# --- IMPERIUM ---
c.execute("DELETE FROM standings WHERE division = 'Imperium Division'")
imperium = [
    ("Imperium Division", "Division 4", 1, "AC Milan", 16, 16, 6, 5, 1, 0, 18, 9, 9, 88.9),
    ("Imperium Division", "Division 4", 2, "Chelsea", 15, 15, 6, 5, 0, 1, 11, 6, 5, 83.3),
    ("Imperium Division", "Division 4", 3, "Liverpool", 13, 13, 6, 4, 1, 1, 14, 6, 8, 72.2),
    ("Imperium Division", "Division 4", 4, "Bayer 04 Leverkusen", 12, 12, 6, 4, 0, 2, 15, 8, 7, 66.7),
    ("Imperium Division", "Division 4", 4, "Bayern Munich", 12, 12, 6, 4, 0, 2, 15, 8, 7, 66.7),
    ("Imperium Division", "Division 4", 6, "Napoli SSC", 10, 10, 5, 3, 1, 1, 11, 8, 3, 66.7),
    ("Imperium Division", "Division 4", 7, "Manchester City", 7, 7, 4, 2, 1, 1, 10, 9, 1, 58.3),
    ("Imperium Division", "Division 4", 8, "Tottenham Hotspur", 7, 7, 5, 2, 1, 2, 12, 13, -1, 46.7),
    ("Imperium Division", "Division 4", 9, "Atletico Madrid", 7, 7, 6, 2, 1, 3, 9, 11, -2, 38.9),
    ("Imperium Division", "Division 4", 10, "Barcelona", 6, 6, 6, 2, 0, 4, 6, 12, -6, 33.3),
    ("Imperium Division", "Division 4", 11, "Inter", 5, 5, 6, 1, 2, 3, 15, 19, -4, 27.8),
    ("Imperium Division", "Division 4", 12, "Manchester United", 4, 4, 5, 1, 1, 3, 8, 11, -3, 26.7),
    ("Imperium Division", "Division 4", 13, "Real Madrid", 2, 2, 5, 0, 2, 3, 6, 10, -4, 13.3),
    ("Imperium Division", "Division 4", 14, "Paris Saint Germaine", 1, 1, 5, 0, 1, 4, 2, 11, -9, 6.7),
    ("Imperium Division", "Division 4", 15, "Arsenal", 0, 0, 2, 0, 0, 2, 1, 5, -4, 0.0),
    ("Imperium Division", "Division 4", 16, "Juventus", 0, 0, 3, 0, 0, 3, 2, 9, -7, 0.0),
]
c.executemany("INSERT INTO standings (division, group_name, place, club, points, played, wins, draws, losses, goals_for, goals_against, goal_diff, percent) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", imperium)

conn.commit()
conn.close()
print("Все 4 таблицы загружены")
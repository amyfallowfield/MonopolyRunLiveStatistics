import requests
import pandas as pd
import traceback
from bs4 import BeautifulSoup
import re

def get_years():
    url = "https://monopoly-run.co.uk"
    response = requests.get(url)
    html = response.text

    soup = BeautifulSoup(html, "html.parser")
    links = soup.find_all("a", href=True)

    years = []
    pattern = re.compile(r'/results/(?:results-)?(\d{4})(?:-(\w*))?')

    for link in links:
        href = link['href']
        match = pattern.search(href)
        if match:
            year = match.group(1)
            month = match.group(2)
            
            if month:
                years.append(f"{year}-{month}")
            else:
                years.append(year)

    return sorted(set(years))

def get_teams(year_param: str):
    try:
        url = f"https://monopoly-run.co.uk/index.php?option=com_ajax&module=results&method=getTeams&format=raw&moduleTitle=Monopoly%20Run%20Results%20{year_param}"
        response = requests.get(url)

        print("Get team names and game number: Success")
        return response.json()["results"]

    except:
        print("Get team names and game number: Fail")
        raise

def get_team_data(url: str):
    rows = []
    try:
        response = requests.get(url)
        data = response.json()

        for team in data["results"]:
            row = [
                (team.get("gp") + 1 if team.get("gp") is not None else "N/A"),
                (team.get("n") or team.get("tn")),
                team["sg"],
                team["b"],
            ]

            print(row)
            rows.append(row)

        return rows

    except:
        print("Get game-related team data: Fail")
        raise

def main(year_param: str):
    try:
        team_data = get_teams(year_param)
        game_numbers = {entry["level"] for entry in team_data}
        rows = []

        for game in (game_numbers):
            url = f"https://monopoly-run.co.uk/index.php?option=com_ajax&module=results&method=getGame&format=raw&moduleTitle=Monopoly%20Run%20Results%20{year_param}&game={game}"
            rows.extend(get_team_data(url))

        print("Get game-related team data: Success")

        df = pd.DataFrame(rows, columns=[
            "game_position",
            "group_name",
            "scout_group",
            "money"
        ])

        df = df.sort_values(by="money", ascending=False)

        df.reset_index(drop=True, inplace=True)
        df.index += 1

        path = f"MRLive-{year_param}.csv"
        df.to_csv(path, index=True)
        print(f"Save data to {path}: Success")

    except Exception as e:
        print(f"Error extracting {year_param}: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    years = get_years()

    for year_param in get_years():
        if "-" in year_param:
            year, month = year_param.split("-")
            year_param = f"{year}%20-%20{month.capitalize()}"

        main(year_param)
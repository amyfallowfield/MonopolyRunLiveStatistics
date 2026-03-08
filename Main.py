import requests
import pandas as pd
import traceback

def get_teams(year: int):
    try:
        url = f"https://monopoly-run.co.uk/index.php?option=com_ajax&module=results&method=getTeams&format=raw&moduleTitle=Monopoly%20Run%20Results%20{year}"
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
                team["gp"] + 1,
                team["n"],
                team["sg"],
                team["b"],
            ]

            print(row)
            rows.append(row)

        return rows

    except:
        print("Get game-related team data: Fail")
        raise

def main(year: int):
    try:
        team_data = get_teams(year)
        game_numbers = {entry["level"] for entry in team_data}
        rows = []

        for game in (game_numbers):
            url = f"https://monopoly-run.co.uk/index.php?option=com_ajax&module=results&method=getGame&format=raw&moduleTitle=Monopoly%20Run%20Results%20{year}&game={game}"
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

        path = f"MRLive-{year}.csv"
        df.to_csv(path, index=True)
        print(f"Save data to {path}: Success")

    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    main(2026)
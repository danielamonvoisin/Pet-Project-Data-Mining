# Pet-Project-Data-Mining
Data Mining personal project on football predictions, team preference, and betting odds.

This Data Mining pet project explores if my preferences as Real Madrid being my absolutely favourite football team has anything to do in my football predictions and whether seeing bookmaker odds (BET365 "cuotas") changes my forecasts. It covers matches involving Real Madrid, FC Barcelona, Espanyol, or Atlético de Madrid. I have choses these teams because I tend to root for Real Madrid and Espanyol and against Barcelona and Atlético. This gives me a way to explore whether those preferences affect the probabilities I assign.


## Research questions
1. Do I assign more probability to teams I support, or less to teams I tend to root against, than the odds imply?
2. Do my forecasts become more accurate after I see the odds?

## Dataset
[41_Match_Predictions.csv](41_Match_Predictions.csv) contains 41 completed matches from 9 October to 4 December 2026. It includes 28 LaLiga matches, 12 Champions League matches, and one Spanish Cup match. Each match appears once, including matches between two of the four clubs.

Column information: 
  - match_id, match_date, competition, home_team, away_team: tells fixture information.
  - before_home_win_pct, before_draw_pct, before_away_win_pct: tells my initial probabilities assigned to each team on a 0-100 scale before seeing the odds provided by the application.
  - after_home_win_pct, after_draw_pct, after_away_win_pct: tells my probabilities assigned to each team after seeing the odds given to each time at each match, using same scale as before columns.
  - odds_home_win, odds_draw, odds_away_win: decimal Bet365 odds for the three outcomes.
  - result_90min: the outcome after regulation time, including stoppage time. 1 means home win, X means draw, and 2 means away win.

## Collection of the predictions mechanism
For my own decisions before knowing the odds, I gave a set of probabilities for each match given my football knowledge of the teams combined with the analysis of the teams’ prior standings (5 last matches + their league classification spot) and recent teams’ physic form (recent injuries to key players, absences, or unfavorable lineups). I then gave a second set after looking at the odds (provided by BET365). The odds were the only new information I used when deciding whether to revise my initial probabilities in the after columns. 

## Reproduce the comparison
First, I divided my forecast percentages by 100. To convert the bookmaker’s decimal odds into probabilities, I took the reciprocal of each of the three odds and divided it by the sum of those reciprocals. This made the estimated probabilities add up to 1, so I could compare them with my BEFORE and AFTER predictions using the Brier score.

Then use all 41 matches for scoring BEFORE, AFTER, and the market benchmark. For each match, subtract 1 from the probability assigned to the outcome that happened and subtract 0 from the other two. So if we have a match: X vs Y, I predicted (80%, 10%, 10%) and X won so (1, 0, 0), the residual is nothing more than (0.80 - 1, 0.10 - 0, 10.0 - 0) = (-0.20, 0.10, 0.10) so subtracting 1 tells me how far my prediction for the winning outcome was from 100%. Then square and sum the three differences to get that match’s Brier score. Average the scores across matches. So, lower scores mean the probabilities were closer to the outcomes.

Compute RMSE across the three outcome probabilities as the square root of the mean Brier score divided by 3. Compare BEFORE and AFTER on the same fixtures.

To analyse team preference, I compare my initial probability of a team winning with the implied market probability for that team. That difference shows how my estimate differs from the market. Also differences in team strength, location, or other information may also explain it.


## How to run the code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python code_for_plots.py

## Sources
- LaLiga results and archived Bet365 odds. [Football-Data.co.uk](https://www.football-data.co.uk/spainm.php)
- Champions League fixtures and results. [UEFA](https://www.uefa.com/uefachampionsleague/)
- Data Mining course materials, Universitat Pompeu Fabra. 

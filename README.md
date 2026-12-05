# Pet-Project-Data-Mining
Data Mining personal project on football predictions, team preference, and betting odds.

This Data Mining pet project explores if my preferences as Real Madrid being my absolutely favourite football team has anything to do in my football predictions and whether seeing bookmaker odds (BET365 "cuotas") changes my forecasts. It covers matches involving Real Madrid, FC Barcelona, Espanyol, or Atlético de Madrid. I have choses these teams because I tend to root for Real Madrid and Espanyol and against Barcelona and Atlético. This gives me a way to explore whether those preferences affect the probabilities I assign.


## Research questions
1. Do I assign more probability to teams I support, or less to teams I tend to root against, than the odds imply?
2. Do my forecasts become more accurate after I see the odds?

## Dataset
The dataset contains a total of 41 completed matches from 9 October to 4 December 2026. Which consists of 28 LaLiga matches, 12 Champions League matches, and one Spanish Cup match. Each fixture appears once, including matches between two of the four clubs always.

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

## Code (applying techniques from the Data Mining course)
Each row represents one of 41 matches and contains my BEFORE and AFTER probabilities, the Bet365 odds, and the actual result. Before analysing the data, the code checks that the match IDs are unique, that the results are labelled 1, X, or 2, and that each set of three forecast probabilities adds up to 100%. This follows the same approach we used in PS01 and PS02, where we checked for missing or inconsistent values before analysing the data.

To score each forecast, I represented the outcome that happened as 1 and the other two as 0. I used NumPy to square the difference between each predicted probability and its corresponding outcome value. Adding those three squared differences gave the Brier score for that match. I also reported RMSE, which connects to PS09 (Forecasting) which in this project, I applied the same squared-error idea to probabilities. Since there are three possible outcomes per match, I divided the mean Brier score by three and took the square root to calculate RMSE.

Figure 1. Do my predictions reflect my team preferences?
For each match involving Real Madrid, Espanyol, Barcelona, or Atlético, I calculated the difference between my BEFORE probability of that club winning and the probability implied by the market odds. I then used groupby() and agg() to calculate the count, median, and mean by club. This is the same pandas pattern I used in PS06 (Interactions-based recommendation).

I used a horizontal Seaborn boxplot, following PS02 (Data cleaning), where we compared Airbnb prices across neighbourhoods. Here, each box summarizes a club’s probability gaps. I also plotted the individual observations and marked each club’s mean with a diamond. The zero line indicates agreement with the market. Points on the right mean I gave the club a higher chance of winning than the odds implied.

My average gap was positive for Madrid and Espanyol and negative for Barcelona. Atlético had the largest positive gap, even though I tend to root against them. So the pattern only partly matched my preferences. My judgement of team strength, recent form, or home advantage could also explain some of the gaps.

Figure 2. Did my forecasts improve after I saw the odds?
I used sns.scatterplot(), following PS07 (Outlier analysis), where we used scatter plots to inspect individual observations. Each point represents one match, with its BEFORE Brier score on the horizontal axis and its AFTER Brier score on the vertical axis. I also calculated the mean Brier score and RMSE for my BEFORE forecasts, my AFTER forecasts, and the market benchmark using the same 41 matches.

## How to run the code
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python code_for_plots.py

## Sources
- LaLiga results and archived Bet365 odds. [Football-Data.co.uk](https://www.football-data.co.uk/spainm.php)
- Champions League fixtures and results. [UEFA](https://www.uefa.com/uefachampionsleague/)
- Data Mining course materials, Universitat Pompeu Fabra. 

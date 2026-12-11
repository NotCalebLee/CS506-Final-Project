# CS506-Final-Project

Project Members: Caleb Lee, Emir Kavukcu, Travis Meyer, Toriana Mullins, Ziad Alharbi

We are following the Spark! project "Boston Bus Equity." Boston's public transport, particularly the MBTA, is a core piece of the Massachusetts bay area. It serves over 1 million people a day and has an estimated economic value of 11.4 billion per year, meaning the quality of service directly impacts people's quality of life (A Better City). The goal of this project is to use MBTA bus data to understand service performance trends by geography.

Main goal:
- To measure how MBTA bus performance varies across the Boston area and identify residents most affected by gaps in service

## Project status

| Goal | Status |
|---|---|
| Measure whether routes meet the timepoint requirements in the MBTA Service Delivery Policy | Done |
| Measure average delay and travel-time variation | Done |
| Find routes where actual times differ significantly from scheduled times | Done |
| Measure performance by location, and test its link to neighborhood income and race | Done |
| Estimate the time riders lose to poor service | Done, as a rough estimate |
| Build a model to predict delays by route, day, and season | Done |
| Add time of day to the delay model | Done |

## What's in this repo

| Location | Contents |
|---|---|
| `boston_bus_equity_checkin.ipynb` | Full analysis, from data download to Figures 1-10. Also builds every file in `data/processed/` |
| `mbta_bus_delay_modeling.ipynb` | Delay prediction models: route-day model (Figure 11) and time-of-day model (Figure 15) |
| `figures/` | All figures as PNG files (Figures 1-15) |
| `data/processed/` | Cleaned datasets and cleaning audit tables |
| `model_results.csv`, `model_holdout_predictions.csv` | Route-day model scores and Oct-Nov 2024 holdout predictions |
| `model_results_time_of_day.csv` | Time-of-day model scores, written by `mbta_bus_delay_modeling.ipynb` |
| `final/data_processing.py` | Separate check of MBTA's own arrival-prediction accuracy |
| `Boston_Bus_Equity_CheckIn_Report.pdf` | October check-in report |
| `Boston_Bus_Equity_November_CheckIn_Report.pdf` | November check-in report |

## How to run

1. **Install Python packages.** From a terminal:

   ```
   pip install numpy pandas scipy matplotlib openpyxl scikit-learn
   ```

   From inside Jupyter, use `%pip install ...` in a cell instead, then restart the kernel, so the packages go into the Python the notebook is using. The analysis notebook also needs the `unzip` tool, which comes with Colab, Linux, macOS, and Git for Windows.

2. **Run `boston_bus_equity_checkin.ipynb`** from the repo's main folder (Run All). It downloads missing raw data into `data/raw/` (over 1 GB, not stored in the repo) and rebuilds any missing file in `data/processed/`. Building the arrival-time tables streams every raw arrival record once, so the first run takes a while. Later runs use the saved files.

3. **Run `mbta_bus_delay_modeling.ipynb`** (Run All). It reads only `data/processed/` and takes a few minutes. If `data/processed/route_day_period_delay.csv` is missing, it prints a message and skips the time-of-day section, so run step 2 first.

To rebuild all cleaned data from scratch, delete `data/processed/` and repeat steps 2 and 3.

`final/data_processing.py` is separate: download the CSV from the [Rapid Transit and Bus Prediction Accuracy Data](https://mbta-massdot.opendata.arcgis.com/datasets/155ab68df00145cabddfb90377201b0e/about) page, save it as `rapid_transit_and_bus_prediction_accuracy_data.csv` in the folder you run the script from, and run `python final/data_processing.py`.

## Data we used

| Data | Coverage used | Used for |
|---|---|---|
| [Bus Arrival Departure Times 2024](https://mbta-massdot.opendata.arcgis.com/datasets/96c77138c3144906bce93d0257531b6a/about) | Weekdays, Jan-Nov 2024 | On-time rate, delay, wait, trip time, and time of day (from the `scheduled` column) |
| [Bus Arrival Departure Times 2020](https://mbta-massdot.opendata.arcgis.com/datasets/4c1293151c6c4a069d49e6b85ee68ea4/about) | Weekdays, Jan-Feb 2020 | Pre-pandemic baseline |
| [Bus Ridership by Trip, Season, Route, Line, and Stop](https://mbta-massdot.opendata.arcgis.com/datasets/8daf4a33925a4df59183f860826d29ee/about) | Weekdays, Fall 2016-2025 | Riders on each route |
| [2025 System-Wide Passenger Survey](https://mbta-massdot.opendata.arcgis.com/datasets/2dac9c48bd3440c2bcf2a220614c667b_0/about) | Bus routes | Race and income of riders |
| [2015-2017 Passenger Survey](https://www.ctps.org/dv/mbtasurvey2018/index.html) | Bus routes | Comparison with earlier riders |
| [MBTA GTFS](https://www.mbta.com/developers/gtfs) | Stops file | Bus stop locations |
| [ACS 5-year median household income, B19013](https://censusreporter.org/tables/B19013/) | 2020-2024, census tracts in Suffolk, Middlesex, Norfolk, Essex, and Plymouth counties | Neighborhood income |
| [ACS 5-year race and ethnicity, B03002](https://censusreporter.org/tables/B03002/) | 2020-2024, same tracts | Neighborhood race |
| [TIGERweb census tract boundaries](https://tigerweb.geo.census.gov/tigerwebmain/TIGERweb_main.html) | 2020 tracts, same counties | Matching stops to tracts |
| [Rapid Transit and Bus Prediction Accuracy Data](https://mbta-massdot.opendata.arcgis.com/datasets/155ab68df00145cabddfb90377201b0e/about) | Bus and subway | Used by `final/data_processing.py` |

## How we processed the data

- **Date ranges:** we compare Jan-Feb 2020 with Jan-Feb 2024 so that season does not affect the change. Other 2024 results use Jan-Nov, because the bus network changed in December 2024.
- **Weekdays only:** weekend schedules differ.
- **On time:** we apply the Service Delivery Policy tests. Scheduled service is judged against the timetable, and frequent service on the gaps between buses. Blank arrival times are left out of the main rate. Counting them as not on time lowers the 2024 rate from 66.3% to 61.4%.
- **Time of day:** each timepoint is placed in a period by its scheduled time, in Boston time (the June-December 2024 files store times in UTC, so we convert them): early (4-7am), AM peak (7-9am), midday (9am-4pm), PM peak (4-6:30pm), or evening (6:30pm-4am, including trips after midnight).
- **Neighborhoods:** we match bus stop coordinates to census tracts with a point-in-polygon check in `matplotlib`, then attach each tract's income and race.
- **Riders:** we use survey results for route groups that list their routes, which cover 56% of boardings.

## What we found

"Yes" means the data back up the claim, but it does not prove what caused it.

| # | What we expected | True? | What we found |
|---|---|---|---|
| H1 | Fewer people ride the bus than before the pandemic, and the drop differs by route | Yes | Weekday riders are at 79% of their Fall 2019 level, and the typical route lost 20%. |
| H2 | Bus trips take longer and are less predictable than scheduled | Partly | A typical trip takes about as long as scheduled, but fast and slow trips on a route differ by about 16 minutes. |
| H3 | Riders wait longer than the schedule suggests | Yes | On frequent routes, the wait is 8.6 minutes, not the 6.9 the schedule suggests. |
| H4 | Some routes are much more reliable than others | Yes | Routes range from 40% to 80% on time. |
| H5 | The 15 target routes perform worse than other routes | Partly | They are on time about as often, but run about 1.4 minutes later on average. |
| H6 | Minority and low-income communities get worse service | Partly | On-time rates are about the same across neighborhoods, but buses run somewhat later in minority and lower-income areas. |
| H7 | A small number of routes cause most of the lost time | Weakly | The 15 routes losing the most time account for 45% of lost hours, but they also carry 38% of riders. |
| H8 | Buses were less reliable in 2024 than before the pandemic | Yes | From early 2020 to early 2024, the on-time rate fell from 73% to 69%, and average delay rose from 2.3 to 3.9 minutes. |

## Delay model

### Route-day model

We predict a route's mean delay on a weekday from information available the day before: the route's recent delay, route facts, and calendar. We compared ridge regression, kNN, a decision tree, a random forest, and gradient boosting against simple baselines, using rolling time-based cross-validation and a final Oct-Nov 2024 test.

| Model | Test error (min) | R² |
|---|---|---|
| Gradient boosting | 1.29 | 0.58 |
| Random forest | 1.34 | 0.55 |
| Ridge regression | 1.38 | 0.52 |
| Baseline: route's last 7 days | 1.52 | 0.41 |

Fitted models beat the 7-day rule by only 0.1 to 0.2 minutes. Holidays are the largest misses.

### Adding time of day

We split each route-day into the five time periods above and predict each route's mean delay for each period. The model uses the same features, plus:

- **Recent delay at the same time of day:** for example, the route's PM peak delay over the last 7 and 28 days.
- **The route's whole-day delay over the last 7 days.**
- **A 0/1 indicator for each period.**

Periods with fewer than 20 timepoint crossings are left out, because their averages are mostly noise. The test set is the same Oct-Nov 2024 holdout.

**Delay by time of day, weekdays Jan-Nov 2024:** buses run latest in the PM peak (6.1 minutes late on average, 59% on time) and least late early in the morning (2.2 minutes, 77% on time).

| Period | Share of timepoints | Mean delay (min) | On time |
|---|---|---|---|
| Early (4-7am) | 8% | 2.2 | 77% |
| AM peak (7-9am) | 14% | 3.5 | 69% |
| Midday (9am-4pm) | 36% | 4.4 | 66% |
| PM peak (4-6:30pm) | 15% | 6.1 | 59% |
| Evening (6:30pm-4am) | 28% | 4.9 | 66% |

**Model results.** Each row is one route, weekday, and period. These errors are larger than the route-day model's, because a single period's average is noisier than a whole day's, so the two tables should not be compared directly.

| Model | Test error (min) | R² |
|---|---|---|
| Gradient boosting | 1.877 | 0.528 |
| Random forest | 1.904 | 0.515 |
| Ridge regression | 1.977 | 0.476 |
| Baseline: same route and period, last 7 days | 2.101 | 0.397 |

Gradient boosting beats the 7-day rule in every period except early morning, where both miss by 1.04 minutes. The biggest gain is in the PM peak, where errors are largest: 2.89 minutes against 3.37 for the rule.

**Does time of day improve whole-day predictions?** No. When we add the period predictions back up to one number per route-day, the test error is 1.319 minutes, compared with 1.293 for the route-day model on the same 6,569 route-days. Time of day helps describe *when* buses are late, and the period model predicts each period better than the simple same-period rule. It does not improve the daily average, which the route-day model already predicts well from recent delay.

Figure 15 shows mean delay and prediction error by period.

## Limitations

- **Weather is not in the model,** so delays caused by snow or heavy rain are not predicted.
- **Holidays are the largest errors.** Each holiday appears only about once in the training data.
- **2024 network only.** The models are trained on Jan-Nov 2024, before the December 2024 bus network redesign, so they may not carry over to the new routes.
- **Blank arrival times.** A blank can be a dropped trip or a data gap, so on-time rates may be somewhat high.
- **Survey coverage.** Rider demographics cover route groups with 56% of boardings.

## Additional sources

- [Service Delivery Policy](https://cdn.mbta.com/sites/default/files/2025-2-7-service-delivery-policy-fall-2024-final.pdf)
- [Livable Streets Better Buses Report](https://d3n8a8pro7vhmx.cloudfront.net/livablestreetsalliance/pages/6582/attachments/original/1569205099/lsa-better-buses-2019-v9-20sep19.pdf?1569205099) (source of the target routes)
- [Economic Impacts of MBTA](https://www.abettercity.org/news-and-events/blog/the-transportation-dividend-transit-investments-and-the-massachusetts-economy)

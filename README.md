# Boston Bus Equity — CS506 Final Report

Project Members: Caleb Lee, Emir Kavukcu, Travis Meyer, Toriana Mullins, Ziad Alharbi

**Presentation:** To be added — YouTube link to the 10-minute presentation.

## Build and run

### Environment

Use **Python 3.12** and run commands from the repository's main folder. The automated build uses a POSIX shell and `make`; the model code and tests were checked on Linux, and Windows users can use WSL. The build launches a local Jupyter kernel, so the environment must permit local kernel connections. The notebooks can also be opened in an existing Jupyter environment. The [dependency file](requirements.txt) records the Python packages and versions. The results were checked here with Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, and scikit-learn 1.8.0.

### Reproduce the model results

From a fresh clone:

```bash
git clone https://github.com/NotCalebLee/CS506-Final-Project.git
cd CS506-Final-Project
make setup
make test
make build
```

`make setup` creates a local `.venv` and installs the dependencies. `make test` runs the small automated checks described below. `make build` executes the existing `mbta_bus_delay_modeling_.ipynb` in place, generating the model scores and figures. The original models and both extensions remain in that one notebook. The build uses the processed CSVs already in the repository.

The default model run needs these files in `data/processed/`:

- `route_day_delay.csv`
- `route_day_period_delay.csv`
- `ridership_route_season.csv`
- `travel_time_all_routes.csv`
- `route_demographics_over_time.csv`

Keep `DEMOGRAPHIC_SOURCE = "2015-17"` in the notebook to reproduce the results reported below. The optional `"2025"` setting reads `data/processed/route_equity_survey.csv` and is a retrospective comparison because that survey postdates the 2024 holdout. Output filenames identify the survey vintage.

For an interactive run, install `requirements.txt` into the notebook's Python environment, open `mbta_bus_delay_modeling_.ipynb` from the repository root, and select Restart Kernel and Run All. The modeling notebook writes Figure 11, **three gradient boosting Figure 13 plots**, Figure 15, Figure 16, and the comparison CSVs. The figures and tables are described below.

### Rebuild the source analysis when needed

To reproduce the descriptive analysis and Figures 1-10, or rebuild missing processed inputs, run:

```bash
make analysis
make build
```

`make analysis` executes `boston_bus_equity_check-in.ipynb`. It downloads missing raw data into `data/raw/` (over 1 GB), so this step needs internet access and the `unzip` command. It reuses cached downloads and processed tables; building the arrival-time tables from raw records takes longer than running the models. A complete three-model run requires the period-level CSV as well as the daily CSV.

Use the committed processed inputs to reproduce the reported model comparison. A completely fresh raw-data download may fetch newer ACS estimates or GTFS stops, because those requests use a latest-release API or current-feed URL.

`final/data_processing.py` is a separate check of MBTA arrival-prediction accuracy. Download the CSV from the [Rapid Transit and Bus Prediction Accuracy Data](https://mbta-massdot.opendata.arcgis.com/datasets/155ab68df00145cabddfb90377201b0e/about) page, save it as `rapid_transit_and_bus_prediction_accuracy_data.csv` in the folder you run the script from, and run `python final/data_processing.py`.

### Tests

Run `make test` before contributing changes. The small test suite checks processed input consistency and important model-data safeguards, including exclusion of the current day's outcome from historical features and preservation of observations when demographic inputs are joined. These checks use small fixtures and local processed files. Model accuracy is evaluated separately with the chronological validation and holdout comparisons below.

The [GitHub Actions workflow](.github/workflows/tests.yml) runs the tests on pushes and pull requests using Ubuntu and Python 3.12. The workflow keeps automated testing lightweight; the full model fit is reproduced with `make build`.

## Project overview

We are following the Spark! project "Boston Bus Equity." Boston's public transport, particularly the MBTA, is a core piece of the Massachusetts bay area. It serves over 1 million people a day and has an estimated economic value of 11.4 billion per year, meaning the quality of service directly impacts people's quality of life (A Better City). The goal of this project is to use MBTA bus data to understand service performance trends by geography.

Goals:

- Measure how on-time rates, mean delay, and rider time loss vary across the Boston area and identify residents most affected by gaps in service.
- Predict next-weekday mean delay and compare holdout MAE with recent-history baselines.
- Measure whether time of day and rider demographics improve prediction on comparable outcomes.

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
| Test whether rider demographics add predictive value | Done: negligible additional value in the tested model |

## What's in this repo

| Location | Contents |
|---|---|
| [`Makefile`](Makefile), [`requirements.txt`](requirements.txt) | Dependency installation, notebook execution, and test commands |
| [`tests/test_project.py`](tests/test_project.py), [`.github/workflows/tests.yml`](.github/workflows/tests.yml) | Small automated checks and the GitHub test workflow |
| [`boston_bus_equity_check-in.ipynb`](boston_bus_equity_check-in.ipynb) | Full analysis, from data download to Figures 1-10. Also builds the processed inputs used by the models |
| [`mbta_bus_delay_modeling_.ipynb`](mbta_bus_delay_modeling_.ipynb) | Original route-day model, time-of-day model, and time-of-day + demographics model in one notebook |
| `figures/` | Analysis figures and modeling diagnostics, including three gradient boosting versions of Figure 13 and the matched model comparison in Figure 16 |
| `data/processed/` | Cleaned datasets and cleaning audit tables |
| `model_results.csv`, `model_holdout_predictions.csv` | Saved results and holdout predictions from the earlier route-day analysis |
| `model_results_time_of_day.csv` | Time-of-day model scores |
| `model_results_time_of_day_demographics_2015_17.csv` | Time-of-day + demographics model scores using the historical survey |
| [`model_comparison_period_2015_17.csv`](model_comparison_period_2015_17.csv) | Direct comparison of period predictions with and without demographics |
| [`model_comparison_route_day_2015_17.csv`](model_comparison_route_day_2015_17.csv) | All three feature sets evaluated on the same complete route-days |
| `model_comparison_daily_predictions_2015_17.csv` | Predictions underlying the matched daily comparison |
| `figures/fig13_feature_importance_2015_17.csv`, `figures/fig13_error_by_timepoint_count_2015_17.csv` | Feature importance and count-quartile errors for the three gradient boosting versions |
| `final/data_processing.py` | Separate check of MBTA's own arrival-prediction accuracy |
| `Boston_Bus_Equity_CheckIn_Report.pdf` | October check-in report |
| `Boston_Bus_Equity_November_CheckIn_Report.pdf` | November check-in report |

## Data we used

| Data | Coverage used | Used for |
|---|---|---|
| [Bus Arrival Departure Times 2024](https://mbta-massdot.opendata.arcgis.com/datasets/96c77138c3144906bce93d0257531b6a/about) | Weekdays, Jan-Nov 2024 | On-time rate, delay, wait, trip time, and time of day (from the `scheduled` column) |
| [Bus Arrival Departure Times 2020](https://mbta-massdot.opendata.arcgis.com/datasets/4c1293151c6c4a069d49e6b85ee68ea4/about) | Weekdays, Jan-Feb 2020 | Pre-pandemic baseline |
| [Bus Ridership by Trip, Season, Route, Line, and Stop](https://mbta-massdot.opendata.arcgis.com/datasets/8daf4a33925a4df59183f860826d29ee/about) | Weekdays, Fall 2016-2025 | Riders on each route |
| [2025 System-Wide Passenger Survey](https://mbta-massdot.opendata.arcgis.com/datasets/2dac9c48bd3440c2bcf2a220614c667b_0/about) | Bus routes | Race and income of riders; optional retrospective demographic predictors |
| [2015-2017 Passenger Survey](https://www.ctps.org/dv/mbtasurvey2018/index.html) | Bus routes; 17 routes in the processed comparison file used by the model | Comparison with earlier riders and the default model's minority and low-income rider shares |
| [MBTA GTFS](https://www.mbta.com/developers/gtfs) | Stops file | Bus stop locations |
| [ACS 5-year median household income, B19013](https://censusreporter.org/tables/B19013/) | 2020-2024, census tracts in Suffolk, Middlesex, Norfolk, Essex, and Plymouth counties | Neighborhood income |
| [ACS 5-year race and ethnicity, B03002](https://censusreporter.org/tables/B03002/) | 2020-2024, same tracts | Neighborhood race |
| [TIGERweb census tract boundaries](https://tigerweb.geo.census.gov/tigerwebmain/TIGERweb_main.html) | 2020 tracts, same counties | Matching stops to tracts |
| [Rapid Transit and Bus Prediction Accuracy Data](https://mbta-massdot.opendata.arcgis.com/datasets/155ab68df00145cabddfb90377201b0e/about) | Bus and subway | Used by `final/data_processing.py` |

### Collection method and source choice

The [analysis notebook](boston_bus_equity_check-in.ipynb) downloads MBTA ZIP files and the historical survey spreadsheet directly, requests the 2025 passenger survey and tract boundaries through paginated ArcGIS/TIGERweb APIs, and retrieves ACS estimates through Census Reporter. Raw files are cached in `data/raw/`; large arrival files are streamed into compact aggregates in `data/processed/`.

MBTA records provide the scheduled and observed service measures and route ridership. Passenger surveys describe the people riding the buses, while ACS estimates describe residents around the stops. Keeping those populations distinct allows us to compare service against both rider composition and neighborhood characteristics.

## How we processed the data

- **Consistent route IDs and ridership:** normalize whitespace, leading zeros, and Silver Line/Crosstown aliases before joining files. Harmonize ridership column names across seasons, remove nonnumeric or negative boardings, and deduplicate records by route, variant, direction, trip time, stop, and stop sequence.
- **Date ranges:** we compare Jan-Feb 2020 with Jan-Feb 2024 so that season does not affect the change. Other 2024 results use Jan-Nov, because the bus network changed in December 2024.
- **Weekdays only:** weekend schedules differ.
- **Missing and implausible times:** count missing actual or scheduled times separately, wrap clock differences across midnight, and exclude delays below -30 or above +120 minutes. Cleaning audit tables retain the exclusion counts.
- **On time:** we apply the Service Delivery Policy tests. Scheduled service is judged against the timetable, and frequent service on the gaps between buses. Blank arrival times are left out of the main rate. Counting them as not on time lowers the 2024 rate from 66.3% to 61.4%.
- **Time of day:** each timepoint is placed in a period by its scheduled time, in Boston time (the June-December 2024 files store times in UTC, so we convert them): early (4-7am), AM peak (7-9am), midday (9am-4pm), PM peak (4-6:30pm), or evening (6:30pm-4am, including trips after midnight).
- **Neighborhoods:** we match bus stop coordinates to census tracts with a point-in-polygon check in `matplotlib`, then attach each tract's income and race.
- **Survey and census gaps:** compute survey shares from Yes / (Yes + No), so unanswered questions are not counted as No. Use route groups with identifiable routes, treat suppressed or nonpositive census income as unavailable, and require at least 500 timepoint crossings for tract-level reliability.
- **Riders:** the descriptive rider-equity analysis uses 2025 survey results for route groups that list their routes, which cover 56% of boardings. The new predictive model uses the smaller historical-survey subset described below.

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

The descriptive figures include [ridership changes (Figure 1)](figures/fig01_ridership_index.png), [variation in route reliability (Figure 5)](figures/fig05_route_reliability.png), and [neighborhood demographics versus service (Figure 9)](figures/fig09_equity_tracts.png). The [analysis notebook](boston_bus_equity_check-in.ipynb) contains the corresponding tables and calculations.

## Delay model

### Prediction target and features

The target is **mean signed delay in minutes**, calculated as `sum_delay / n / 60` for each route-day, or each route-day-period in the extensions. Positive values mean late service. The original model uses 17 predictors:

| Feature group | Inputs | Definition and reason for inclusion |
|---|---|---|
| Recent delay | `lag7`, `lag28`, `lag_sameweekday` | Timepoint-weighted mean delay over the preceding 7 and 28 calendar days, and delay exactly one week earlier; capture recent conditions and weekly patterns |
| Observation volume | `log_nlag` | `log1p` of average daily timepoint counts over the preceding 28 days; describes the volume of recorded service |
| Historical conditions | `delay_2020` | Route's weighted Jan-Feb 2020 mean delay; provides a pre-pandemic reference |
| Ridership | `log_board` | `log1p` of Fall 2023 weekday boardings; captures differences in route demand |
| Route characteristics | `sched_trip_min`, `is_target` | Scheduled trip duration and membership in the 15 target routes |
| Calendar | `holiday`, `near_holiday`, `school_vacation`, `school_out` | Indicators for holidays, adjacent days, school vacation, and summer break |
| Weekday | `dow0`-`dow4` | Monday-Friday indicators; allow recurring weekday differences |

Rows need at least five earlier observed days in the preceding 28-day window. Historical windows exclude the current day; missing same-weekday delay falls back to the 28-day history. Remaining missing predictors are filled by a median imputer fitted within each training partition. The time-of-day version calculates service histories within route and period and adds six predictors; the demographic version adds two more, for **17, 23, and 25 predictors** respectively. The feature construction is implemented in the [modeling notebook](mbta_bus_delay_modeling_.ipynb).

### Route-day model

We predict a route's mean delay on a weekday from information available the day before: the route's recent delay, route facts, and calendar. We compared ridge regression, kNN, a decision tree, a random forest, and gradient boosting against simple baselines. Training uses Jan-Sep 2024, with expanding time-based cross-validation over June-September and a final Oct-Nov 2024 holdout. **Gradient boosting was selected using the original training cross-validation** and remains the algorithm used for the three Figure 13 diagnostics.

Ridge provides a regularized linear reference, kNN predicts from similar feature profiles, and tree models allow nonlinear relationships and interactions. Ridge and kNN use training-fitted standardization. Every model's preprocessing is refitted within each validation fold. Gradient boosting uses 200 trees of maximum depth 3, a learning rate of 0.05, subsampling of 0.8, and random seed 506; these settings are held fixed across the three feature sets. MAE measures typical absolute error in minutes, RMSE emphasizes larger misses, and R² summarizes variation explained.

The original daily results below use all **6,569 holdout route-days**. Error is mean absolute error (MAE), in minutes. Lagged features use only earlier dates and are updated as earlier holdout days become observed, so this is an evaluation of rolling day-ahead predictions. Source: the [modeling notebook](mbta_bus_delay_modeling_.ipynb).

| Model | Holdout MAE (min) | R² |
|---|---|---|
| Gradient boosting | 1.29 | 0.58 |
| Random forest | 1.34 | 0.55 |
| Ridge regression | 1.38 | 0.52 |
| Baseline: route's last 7 days | 1.52 | 0.41 |

Fitted models beat the 7-day rule by only 0.1 to 0.2 minutes. Holidays are the largest misses.

### Adding time of day

We split each route-day into the five time periods above and predict each route's mean delay for each period. Historical service features are recomputed within each route and period: for example, the route's PM peak delay over the last 7 and 28 days. The six additional predictors are the route's whole-day delay over the last 7 days and five 0/1 period indicators.

Period-level training and scoring keep observations with at least 20 timepoint crossings to reduce instability in small averages. This gives **113,947 training rows and 25,977 holdout rows**, with the same Oct-Nov 2024 holdout dates. Small periods are also predicted when constructing complete daily averages for the comparison below.

**Delay by time of day, weekdays Jan-Nov 2024:** buses run latest in the PM peak (6.1 minutes late on average, 59% on time) and least late early in the morning (2.2 minutes, 77% on time).

| Period | Share of timepoints | Mean delay (min) | On time |
|---|---|---|---|
| Early (4-7am) | 8% | 2.2 | 77% |
| AM peak (7-9am) | 14% | 3.5 | 69% |
| Midday (9am-4pm) | 36% | 4.4 | 66% |
| PM peak (4-6:30pm) | 15% | 6.1 | 59% |
| Evening (6:30pm-4am) | 28% | 4.9 | 66% |

**Model results.** Each row is one route, weekday, and period. These errors are larger than the route-day model's, because a single period's average is noisier than a whole day's, so the two tables should not be compared directly.

| Model | Holdout MAE (min) | R² |
|---|---|---|
| Gradient boosting | 1.877 | 0.528 |
| Random forest | 1.904 | 0.514 |
| Ridge regression | 1.977 | 0.476 |
| Baseline: same route and period, last 7 days | 2.101 | 0.397 |

Gradient boosting beats the 7-day rule in every period except early morning, where both miss by 1.04 minutes. The biggest gain is in the PM peak, where errors are largest: 2.89 minutes against 3.37 for the rule.

[Figure 15](figures/fig15_time_of_day.png) shows mean delay and prediction error by period. Period scores are saved in [`model_results_time_of_day.csv`](model_results_time_of_day.csv).

### Adding demographics: the third model

The newest model extends the time-of-day model with exactly two predictors: **minority rider share** (`minority_pct`) and **low-income rider share** (`low_income_pct`). The number of predictors rises from 23 to 25. The algorithms, hyperparameters, time periods, lag construction, training dates, holdout dates, and outcome are unchanged. Both period variants use exactly the same 113,947 training rows and 25,977 holdout rows, so their comparison isolates the addition of these two inputs.

The default inputs are the historical percentages from [`data/processed/route_demographics_over_time.csv`](data/processed/route_demographics_over_time.csv), based on the **2015-2017 MBTA/CTPS passenger survey**. These describe surveyed riders on a route, rather than census-tract residents. The file contains the 17-route overlap used for the earlier survey-vintage comparison; it is a subset of the historical survey. Observed demographics cover **17 of the 143 model routes** and **3,721 of 25,977 holdout period rows (14.3%)**. Rows without observed demographics are retained, with missing values filled using medians fitted on the training data. Service outcomes such as delay and on-time rate are excluded from the demographic inputs.

**Gradient boosting on identical period observations:**

| Feature set | Holdout MAE (min) | Holdout RMSE (min) | R² |
|---|---:|---:|---:|
| Time of day | 1.8767 | 2.9246 | 0.5285 |
| Time of day + demographics | 1.8753 | 2.9221 | 0.5292 |

Adding demographics lowers MAE by **0.00136 minutes, or about 0.08 seconds (0.07%)**. This is a negligible observed improvement. Full-precision results for all five algorithms are in [`model_comparison_period_2015_17.csv`](model_comparison_period_2015_17.csv).

### Comparing all three versions on the same daily target

To compare the original daily model with both period models, we combine each route-day's period predictions using its observed timepoint counts as weights. A day is included only if the period data reproduce both the full daily timepoint count and the daily delay total. This gives **6,427 common route-days**, excluding 142 days with incomplete period coverage from the original 6,569-day holdout. All three models are scored against the same daily outcomes.

| Gradient boosting feature set | Route-days | Holdout MAE (min) | Holdout RMSE (min) | R² |
|---|---:|---:|---:|---:|
| **Original** | 6,427 | **1.2851** | **1.8530** | **0.5864** |
| Time of day | 6,427 | 1.3105 | 1.8879 | 0.5706 |
| Time of day + demographics | 6,427 | 1.3110 | 1.8901 | 0.5696 |

**The original gradient boosting model remains best for daily prediction.** Time of day describes when buses are late and supports predictions for individual periods, but it does not improve this model's daily average predictions. Adding demographics leaves daily accuracy effectively unchanged relative to the time-of-day model, with a small increase of 0.00048 minutes in MAE.

The original model's MAE is slightly different from the earlier 1.29-minute result because this table uses the stricter common sample. The aggregation uses realized timepoint counts for retrospective evaluation. Results for all five algorithms and all three feature sets are in [`model_comparison_route_day_2015_17.csv`](model_comparison_route_day_2015_17.csv) and [Figure 16](figures/fig16_model_feature_comparison_2015_17.png).

### What the demographic result means

**The available historical rider-demographic measures provide little additional forecasting information after recent delay history and the existing predictors.** Both demographic features also have zero measured permutation importance on the sampled holdout rows: shuffling either variable did not increase MAE. These estimates describe the fitted model on that sample; they do not establish that the variables are never used in a tree or that demographics have no relationship with service quality. See the [feature-importance results](figures/fig13_feature_importance_2015_17.csv) and [permutation-importance methodology](https://scikit-learn.org/stable/modules/permutation_importance.html).

Recent delay history can already reflect persistent differences between routes, leaving demographic variables little additional information to contribute. Limited historical-survey coverage and median imputation also restrict what this test can establish. The earlier equity finding therefore remains **H6: partly supported**: on-time rates were similar across neighborhoods, while mean delays were somewhat higher in minority and lower-income areas. The new model comparison measures incremental predictive value; it does not rule out those disparities or establish causation.

### Figure 13: three gradient boosting diagnostics

There are **three Figure 13 plots**, one for each feature set, all using gradient boosting:

- **Left panel:** the increase in MAE when a feature is shuffled, using a fixed sample of 1,000 holdout observations and 10 shuffles. Error bars are ±1 standard deviation across shuffles. The two period models use identical sampled rows. The demographic version shows both added features, including when their importance is zero.
- **Right panel:** model MAE versus the seven-day rule by recorded timepoint-count quartile, using the full holdout: 6,569 route-days for the original model or 25,977 route-day-periods for each extension. For a direct three-way daily comparison, use the matched table above or Figure 16.

**Original features**

![Figure 13: original gradient boosting feature importance and errors by timepoint count](figures/fig13_original_gradient_boosting.png)

**Time of day**

![Figure 13: time-of-day gradient boosting feature importance and errors by timepoint count](figures/fig13_time_of_day_gradient_boosting.png)

**Time of day + demographics (2015-2017 survey)**

![Figure 13: time-of-day plus demographics gradient boosting feature importance and errors by timepoint count](figures/fig13_time_of_day_demographics_2015_17_gradient_boosting.png)

## Limitations

- **Weather is not in the model,** so delays caused by snow or heavy rain are not predicted.
- **Holidays are the largest errors.** Each holiday appears only about once in the training data.
- **2024 network only.** The models are trained on Jan-Sep 2024 and evaluated on Oct-Nov 2024, before the December 2024 bus network redesign, so they may not carry over to the new routes.
- **Blank arrival times.** A blank can be a dropped trip or a data gap, so on-time rates may be somewhat high.
- **Survey coverage and age.** The descriptive 2025 rider survey covers route groups with 56% of boardings. The default predictive model uses a smaller 2015-2017 subset: 17 of 143 routes and 14.3% of holdout period rows have observed demographics. Most rows use training-median imputation, and older rider shares may not represent 2024 composition. These limits weaken conclusions about demographic predictive value.
- **Survey timing.** The optional 2025 demographic model is retrospective because the survey was collected after the 2024 prediction period. Its results should be reported separately from the default historical-survey run.
- **Prediction and disparities answer different questions.** Negligible added predictive value does not imply equal service across demographic groups. The model comparison does not identify a causal effect, and no formal significance test of the small difference in predictive error is reported.

## Contributing

Make focused changes on a branch and describe which data, feature, or result they affect. Run `make test`; when changing model inputs or training, also run `make build` and update the relevant scores, figures, and report text. Keep raw downloads in the ignored `data/raw/` directory, document any new data source, and retain the same comparison samples when reporting changes in performance.

## Additional sources

- [Service Delivery Policy](https://cdn.mbta.com/sites/default/files/2025-2-7-service-delivery-policy-fall-2024-final.pdf)
- [Livable Streets Better Buses Report](https://d3n8a8pro7vhmx.cloudfront.net/livablestreetsalliance/pages/6582/attachments/original/1569205099/lsa-better-buses-2019-v9-20sep19.pdf?1569205099) (source of the target routes)
- [Economic Impacts of MBTA](https://www.abettercity.org/news-and-events/blog/the-transportation-dividend-transit-investments-and-the-massachusetts-economy)

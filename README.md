# Predicting Flight Delays from Airline Reviews

Course project for ECO482 (Machine Learning for Financial Econometrics). Tests
whether an airline's customer sentiment carries any signal about its
operational reliability, by merging review text with real US flight delay
data and using both to classify whether an airline/airport/month saw any
arrival delay.

## Data

- **Airline reviews**: ~23,600 reviews scraped from airlinequality.com
  (`Airline Review Dataset Getter.py`, BeautifulSoup), covering rating,
  travel class, traveller type, and free-text review per flight.
- **Delay data**: `Airline_Delay_Cause` (US DOT/BTS on-time performance
  cause breakdown, by carrier/airport/month), joined with `airports.csv`
  and `runways.csv` for airport type and runway surface.

## Approach

1. **Clean and merge** (`ECO482_Cleaned_Dataset_for_Classification.ipynb`):
   standardize columns, fix dtypes, impute missing rating fields, join the
   delay-cause dataset with airport metadata.
2. **Review NLP** (`FINAL_PYTHON_FILE.ipynb`):
   - LDA topic modeling (bigram phrases, coherence-scored across 1-14
     topics, settled on 7) to see what reviewers actually talk about.
   - Sentiment scoring per review (VADER + TextBlob), averaged to one
     sentiment score per airline.
3. **Classification**: merge per-airline sentiment into the delay-cause
   data, label each row `delay = 1` if `arr_delay > 0`, and predict it from
   carrier, airport, airport type, runway surface, and review sentiment.
   Logistic Regression, KNN, Gradient Boosting, and Random Forest, each
   tuned with 5-fold `GridSearchCV`.

Note this predicts delay at the carrier/airport/month aggregate level (the
grain of the BTS delay-cause data), not a single flight.

## Results

| Model | Accuracy | AUC |
|---|---|---|
| Logistic Regression | 0.948 | 0.762 |
| KNN (k=7) | 0.945 | 0.689 |
| Gradient Boosting | 0.950 | 0.859 |
| Random Forest | 0.951 | **0.902** |

Random Forest was the best model on both metrics. Accuracy alone is
inflated by the base rate (most carrier/airport/months have at least one
delay), so AUC is the more honest comparison, and the gap between it and
logistic regression shows real non-linear structure worth catching.

## Caveats

- Course project, not a maintained package. No requirements.txt, no
  tests, notebooks assume `nltk` corpora (`stopwords`, `wordnet`,
  `vader_lexicon`) are already downloaded locally.
- `ECO482_Cleaned_Dataset_for_Classification.ipynb` references an
  `iata-icao.csv` airport code crosswalk that isn't included in this
  repo. It's only needed to regenerate `airline_delays_cleaned.csv`
  from raw scratch — that file is already committed, so this doesn't
  block reproducing the classification results.

## Running it

```
# 1. Scrape reviews (optional, Airline_review.csv is already saved)
python "Raw Data + Cleaning Code/Airline Review Dataset Getter.py"

# 2. Clean + merge delay data
jupyter notebook "Raw Data + Cleaning Code/ECO482_Cleaned_Dataset_for_Classification.ipynb"

# 3. NLP + classification
jupyter notebook "Raw Data + Cleaning Code/FINAL_PYTHON_FILE.ipynb"
```

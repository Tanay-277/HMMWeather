# HMMWeather: Hidden Markov Model for Weather Prediction

An academic Python/Streamlit project for exploring weather patterns with a
Hidden Markov Model. Developed collaboratively during March-April 2026, based
on repository history. See [CREDITS.md](CREDITS.md) for contributor attribution,
external data, libraries, and references.

## What the current code does

- Fetches daily historical temperature, humidity, pressure, precipitation and
  weather codes through Open-Meteo, with location search through its geocoding API.
- Accepts a CSV with `Date`, `Temp`, `Humidity`, `Pressure`, and `Precipitation`.
- Handles missing values, applies quantile-based discretization, encodes
  observations, and splits sequences chronologically for training and testing.
- Fits `hmmlearn.CategoricalHMM`, decodes hidden-state sequences, visualizes
  transition probabilities, and propagates state probabilities over a chosen horizon.
- Provides interactive Plotly charts, a Folium location map, and report exports.
- Includes synthetic-data generation, season-assignment and change-point helpers,
  and an experimental AIC/BIC state-count comparison utility. These helpers are
  not all part of the default app workflow.

Despite the historical class name `WeatherGaussianHMM`, the current estimator
uses categorical emissions. It is not a GaussianHMM or MultinomialHMM.

## Run locally

Use Python 3.10 or newer and a virtual environment:

```sh
python -m venv .venv
# Activate .venv using your shell's activation command.
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The checked-in Streamlit configuration uses port **8502**. Follow the URL printed
by Streamlit. Run the existing model/data tests with:

```sh
python tests/test_suite.py
```

The 2026-12-16 review found an existing prediction failure for an encoded category
outside the trained emission alphabet. See the [review](docs/SECURITY_REVIEW.md)
for the exact result. The new request-file isolation tests pass:
`python -m unittest tests.test_security_regressions -v`.

## Interpretation and limitations

This is an educational weather-pattern model. Latent-state identifiers are
learned without semantic supervision; the labels Stable, Transitional and
Volatile are project display conventions, not independently validated physical
classes. Weather-code-derived Sunny/Rainy/Cloudy labels use a different label
space and do not automatically validate these latent-state names.

Future-state probabilities come from transition-matrix propagation. They are
not forecasts of temperature or precipitation amounts. The displayed confidence
is a heuristic transformation of sequence likelihood, not calibrated forecast
accuracy. The app also adjusts/clips displayed forecast probabilities, so these
displays should not be interpreted as unmodified model posteriors.
The existing evaluation needs validation of label alignment and preprocessing
leakage before supporting performance claims: quantile bins and
the observation vocabulary are currently computed before the train/test split.
No accuracy percentage or production-readiness claim is made here.

## Data attribution

Historical weather data: [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api).
Location search: [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api),
whose location data is based on [GeoNames](https://www.geonames.org/).
Open-Meteo data is provided under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Observe the separate [API service terms](https://open-meteo.com/en/terms),
including the free service's non-commercial-use conditions.

The app transforms downloaded daily values into categorical observations and
learned state sequences. These transformations and model outputs are project
work, not unmodified forecasts supplied by Open-Meteo. Preserve source credits
when sharing downloaded data or derived reports. Uploaded CSVs retain the
uploader's original provenance and terms; synthetic samples are generated locally.

## Contributors, licensing and security

Repository history credits **Tanay-277** and **Sarthak Prasad Kulkarni**, plus an
older commit recorded as `Your Name` whose identity is not inferred here. See
[CREDITS.md](CREDITS.md) for contribution boundaries and existing references.

The repository has no explicit open-source code license at this revision.
The former phrase "educational purposes" did not constitute a license grant.
Public visibility does not establish permission to redistribute the project code;
the copyright holders should select a license together. External libraries and
data keep their own terms.

See [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md) for the scoped review,
hardening changes, checks and remaining deployment considerations.

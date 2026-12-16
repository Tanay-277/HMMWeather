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

The category-index failure found in the 2026-12-16 review is fixed. The original
suite and four model/security regression tests pass. Run the regressions with
`python -m unittest tests.test_model_regressions tests.test_security_regressions -v`.
Historical findings remain in the [review](docs/SECURITY_REVIEW.md).

## Interpretation and limitations

This is an educational weather-pattern model. Latent-state identifiers are
learned without semantic supervision; the labels Stable, Transitional and
Volatile are project display conventions, not independently validated physical
classes. Weather-code-derived Sunny/Rainy/Cloudy labels use a different label
space and do not automatically validate these latent-state names.

Future-state probabilities come from transition-matrix propagation. They are
not forecasts of temperature or precipitation amounts. The displayed confidence
is a geometric mean per-observation likelihood, not calibrated forecast accuracy.
The app now displays the propagated state marginal without cosmetic clipping.
The chronological split happens before fitting quantile edges and observation
vocabulary; unseen combinations map to a reserved, smoothed emission symbol.
Raw label agreement still needs semantic alignment against independently validated
weather classes. No validated forecast-accuracy or production-readiness claim is made.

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

Original project code is licensed under [MIT](LICENSE). External data and
libraries retain their own terms, including Open-Meteo attribution requirements.
The free public Open-Meteo endpoints used here do not need a provider key; no
shared credential or unnecessary BYOK form is introduced.

See [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md) for the scoped review,
hardening changes, checks and remaining deployment considerations.

## Public project overview and QR card

Read the [public project overview](https://combustrrr.github.io/project-overviews/hmmweather/) or use the
[QR card and downloadable summary](docs/portfolio/README.md). Source-code
visibility, application licences and third-party rights remain unchanged.

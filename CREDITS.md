# Contributors, sources and attribution

## Team contributions

Git history records development from March 20 to April 9, 2026:

- **Tanay-277**: repository setup, launch/setup scripts, UI/theme work, location
  search and selection, and session-state improvements.
- **Sarthak Prasad Kulkarni**: preprocessing/model extensions, application service
  and Open-Meteo ingestion, data-fetching/error-handling improvements, and work on
  multi-step state-probability propagation and model/UI integration.
- An older commit is attributed to **Your Name**. Its identity is not established
  by the metadata; it is not assigned to either contributor here.

This summary is based on commits and is not an exhaustive assignment of every
line. HMM theory, established algorithms, weather data, and library implementations
are external work. The team built and integrated the project application.

## External data

- [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api):
  daily historical weather inputs. The service documents its upstream reanalysis
  sources; do not attribute the original meteorological datasets to this project.
- [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api):
  location search, using location data from [GeoNames](https://www.geonames.org/).
- [Open-Meteo terms](https://open-meteo.com/en/terms) and
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): data attribution and
  service-use conditions are separate from the project code's licensing status.

The pipeline discretizes input variables and generates learned state sequences;
these are transformations of the data. User-uploaded files need their own source
and license attribution. Synthetic weather samples are project-generated examples.

## Software used

- [hmmlearn](https://hmmlearn.readthedocs.io/en/stable/tutorial.html): HMM fitting,
  Viterbi decoding and posterior calculations. The active estimator is CategoricalHMM.
- [Streamlit](https://docs.streamlit.io/): application UI.
- [NumPy](https://numpy.org/), [pandas](https://pandas.pydata.org/),
  [SciPy](https://scipy.org/), [scikit-learn](https://scikit-learn.org/): numerical,
  data-processing and ML dependencies.
- [Plotly](https://plotly.com/python/), [Folium](https://python-visualization.github.io/folium/),
  and [streamlit-folium](https://github.com/randyzwitch/streamlit-folium): charts/maps.
- [ruptures](https://centre-borelli.github.io/ruptures-docs/): change-point helper.
- [Requests](https://requests.readthedocs.io/), [pytz](https://pypi.org/project/pytz/),
  and [streamlit-autorefresh](https://github.com/kmcgrady/streamlit-autorefresh): utilities.
- [Geist fonts via Fontsource](https://fontsource.org/fonts/geist-sans): externally
  hosted fonts referenced in `src/ui_config.py`. Map-tile attribution is provided
  through Folium's configured tile layer.

These projects retain their own copyrights and licenses. Consult the upstream
license for each installed version; this repository does not relicense them.

## Existing project references

The earlier README explicitly referenced the following learning/design resources;
they are retained here as references rather than claimed original work:

- [Hidden Markov models](https://en.wikipedia.org/wiki/Hidden_Markov_model).
- [Viterbi algorithm](https://en.wikipedia.org/wiki/Viterbi_algorithm).
- [hmmlearn documentation](https://hmmlearn.readthedocs.io/).
- [Streamlit documentation](https://docs.streamlit.io/).
- [Brutalist website design examples](https://brutalistwebsites.com/) (historical
  design reference; the current UI uses a lighter theme).

Additional background listed by the hmmlearn tutorial: Lawrence R. Rabiner,
"A tutorial on hidden Markov models and selected applications in speech
recognition," Proceedings of the IEEE 77(2), 257-286 (1989).
This is background attribution, not a claim that the team implemented the library's
training/decoding algorithms from that paper or previously consulted it directly.

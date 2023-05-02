# Reporting
Experiments with creating a data pipeline for Data Services reporting

## Repository structure

To run run files in this repository you'll need the `config.ini` file with the secrets, plus 2 folders that don't sync with this repository because they contain proprietary data: data/ and results/. `results/` can be empty as it will be where results data is stored. `data/` should have at least one file in it containing academic calendar dates, and more to be added later.
```
reporting
  |
  config.ini (not synced, contains secrets for api calls)
  |
  ---------- scripts
  |
  ---------- data (not synced, contains manual downloads of data
  |
  ---------- tests (never done tests before, so just playing around with how this might look)
  |
  ---------- results (not synced because contains confidential data)
  ```

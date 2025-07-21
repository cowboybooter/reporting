# Reporting
Experiments with creating a data pipeline for Data Services reporting

## Introduction
I built this because I wanted to experiment with using Springshare APIs and because I was excited about the possibility of creating a data pipeline out of our reporting in Data Services. However, there are a number of obstacles, some of which are just about the state of our data, and some of which are about what technologies we would want to use for a reporting stack. See the final section of this ReadMe for more on these bigger questions.

## Repository structure

To run run files in this repository you'll need the `config.ini` file with our secrets, plus 2 folders whose contents are not synced: `data/` and `results/`. `results/` is where results data is stored. `data/` should have at least one file in it containing academic calendar dates, as well as csvs with more confidential data. Contact Gabriele for those files.
```
reporting
  |
  config.ini (not synced, contains secrets for api calls)
  |
  ---------- python
  |
  ---------- data (only empty folder synced; to hold manual data that will be useful in analysis, but isn't yet being used by the code)
  |
  ---------- tests
  |
  ---------- results (only empty folder synced; for holding confidential data outputs of queries)
  ```
## About the APIs

Springshare APIs are quite bare-bones. They work based on an `access token` that expires after an hour. 
Springshare has a slightly different API structure for its [LibCal ](https://ask.springshare.com/libcal/faq/1407) and [LibInsight](https://ask.springshare.com/libinsight/faq/442) APIs. Our config file is written to use Data Services configured application codes, but anyone with Admin Access to the LibCal and LibInsight APIs can set up their own application codes.

## Getting Started

To run the python scripts in this repository, run the following code that creates a virual enviornment from local python3 distribution, activates that virtual enviornment, and installs (via pip) modules this repository depends on.

```{bash}
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
## Testing

To run testing suite, run the following command from the top level of the repository.

```{bash}
pytest tests/
```

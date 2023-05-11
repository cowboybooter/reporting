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
  ---------- R
  |
  ---------- data (only empty folder synced; to hold manual data that will be useful in analysis, but isn't yet being used by the code)
  |
  ---------- tests (never done tests before; just exploring)
  |
  ---------- results (only empty folder synced; for holding confidential data outputs of queries)
  ```
## About the APIs

Springshare APIs are quite bare-bones. They work based on an `access token` that expires after an hour. 
Springshare has a slightly different API structure for its [LibCal ](https://ask.springshare.com/libcal/faq/1407) and [LibInsight](https://ask.springshare.com/libinsight/faq/442) APIs. Our config file is written to use Data Services configured application codes, but anyone with Admin Access to the LibCal and LibInsight APIs can set up their own application codes.

### Questions for this version
#### Decorator function secure?
In order to not create a new access token every time I query the API, with the help of ChatGPT 3.5 I wrote a decorator function based on the [recommendations in this Medium article](https://medium.com/@vinicius.ronconi/using-python-decorators-to-handle-expired-oauth-tokens-55e78316a188). It appears to be working. However, I've never done this before and it's possible it's broken in some mysterious way that I don't yet understand. Feedback welcome.
#### Handling empty responses?
I've tried handling empty responses a few different ways so that it won't break code that transforms the json into dataframes. Not always sure what is best, and would like to systematize where possible.

#### Making reusable parts?
Even in this tiny experiment I'm now re-using the decorator function code across different files. What are best practices for defining functions in a single file and then calling them? I need to learn about methods and classes I think. This will also make unit testing possible

## Larger conceptual questions

### Data Issues
- We collect manual information on drop-in consultations, and need a process for aggregating that data. Where is that?
- What have we done with the legacy pre-pandemic data that was in spreadsheets? Is there a way to standardize that and keep it somewhere?
- If we delete users (such as student peer consultants who have graduated) from LibCal, their appointment history is deleted (this is not true of reporting on LibInsight). Should we be uploading them to a consultations form in LibInsight? If so, should we normalize to one of the existing forms, or can we create our own/add it to our existing?

### Technology stack questions
- Springshare doesn't expose Booking Form responses in its API, which means we can't report complete workshop data from the API. However, I think we can access all our other needs for data reporting out of Springshare from our API.
- Does Cognos have an API? I don't think so.
- Do we want a Shiny dashboard or a PowerBI dashboard? 
- One dream would be some sort of data cleaning pipeline that ends in cleaned data that can be reported from using whatever front end we like. However, we don't have a database that's a good fit for this; the data in Sprinshare is really messier and getting messier over time as we update booking forms, etc. (which is why it would be amazing to just clean it once). Do we build our own sqlite database? Or just have strict rules about what the data structures of some set of intermediate csv files should look like? How would we manage version control?
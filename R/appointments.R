library(config)
library(tidyverse)
library(httr2)

client_id <-  as.character(config::get("libcal_client_id"))
access_url <- config::get("libcal_access_url")
libcal_url <- config::get("libcal_url")

client <- oauth_client(
  id = client_id,
  secret = obfuscated(config::get("libcal_client_secret")),
  token_url = access_url,
  name = "libcal-oauth-test"
)

request(libcal_url) |>  
  req_oauth_auth_code(client, auth_url = access_url) |> 
  req_perform() |> 
  resp_body_json()





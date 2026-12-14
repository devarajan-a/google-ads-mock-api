# Google Ads Search Python Mock

A local, dependency-free mock for the Google Ads API Search endpoint. The mock returns the editable response stored in google_ads_response.json.

## Run it

Requires Python 3.10 or newer. Keep the Python and JSON files in the same folder.

~~~powershell
cd "<folder containing these files>"
python .\google_ads_mock.py
~~~

The server listens on http://127.0.0.1:8002.

## Postman request

- Method: POST
- URL: http://127.0.0.1:8002/v26/customers/1234567890/googleAds:search
- Authorization: Bearer Token
- Token: dev-google-ads-token
- Body: raw JSON, for example:

~~~json
{
  "query": "SELECT customer.id, campaign.id, metrics.impressions FROM campaign"
}
~~~

The mock validates only the local development bearer token. It ignores the GAQL query and returns the saved response, so edit google_ads_response.json to change the result. The file is reloaded for each request.

For Postman Web, choose the Desktop Agent to reach localhost. The Postman desktop app can access localhost directly.

## Configure a local test token

Set a development token before starting the server:

~~~powershell
$env:GOOGLE_ADS_MOCK_ACCESS_TOKEN = "your-local-test-token"
python .\google_ads_mock.py
~~~

Use the same value as the Postman Bearer Token. The mock does not contact Google or validate a real Google OAuth token. Do not use a production token for mock calls.

## Routes

- POST /v26/customers/{customerId}/googleAds:search
- GET /health

The Google Ads API version is configurable with GOOGLE_ADS_API_VERSION. The current configured version is v26.
import json
from os.path import dirname, abspath, join
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi import HTTPException


current_dir = dirname(abspath(__file__))
wellknown_path = join(current_dir, ".well-known")
historical_data = join(current_dir, "weather.json")

app = FastAPI()
app.mount("/.well-known", StaticFiles(directory=wellknown_path), name="static")


# load historical json data and serialize it:
with open(historical_data, "r") as f:
    data = json.load(f)

@app.get('/')
def root():
    """
    Allows to open the API documentation in the browser directly instead of
    requiring to open the /docs path.
    """
    return RedirectResponse(url='/docs', status_code=301)


@app.get('/countries')
def countries():
    return list(data.keys())


@app.get('/countries/{country}')
def country_cities(country: str):
    """Return the list of cities for a given country/region."""
    if country not in data:
        raise HTTPException(status_code=404, detail="Country not found")
    return list(data[country].keys())


@app.get('/countries/{country}/{city}/{month}')
def monthly_average(country: str, city: str, month: str):
    return data[country][city][month]

# Generate the OpenAPI schema:
openapi_schema = app.openapi()
with open(join(wellknown_path, "openapi.json"), "w") as f:
    json.dump(openapi_schema, f)


# --- Tests ---
# A simple pytest-style test that checks the /countries/Spain route.
if __name__ == "__main__":
    # Avoid running tests on import; this block can be executed manually.
    from fastapi.testclient import TestClient
    import pytest

    client = TestClient(app)

    def test_spain_cities():
        """Verify that requesting cities for Spain returns the expected list."""
        resp = client.get('/countries/Spain')
        assert resp.status_code == 200
        # The API currently exposes only Seville for Spain
        assert resp.json() == ["Seville"]

    # Run the test when executing the module directly
    pytest.main([__file__, '-q'])
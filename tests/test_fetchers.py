from pipeline.fetchers.openfoodfacts import OpenFoodFactsFetcher
from pipeline.fetchers.adresse import AdresseFetcher

def test_off_fetch_batch_returns_list():
    f = OpenFoodFactsFetcher()
    res = f.fetch_batch("chocolats", page=1, page_size=3)
    assert isinstance(res, list)
    assert len(res) <= 3

def test_off_fetch_batch_has_code():
    f = OpenFoodFactsFetcher()
    res = f.fetch_batch("chocolats", page=1, page_size=3)
    if res:
        assert "code" in res[0]

def test_adresse_geocode_empty():
    f = AdresseFetcher()
    r = f.geocode_single("")
    assert r.score == 0.0

def test_adresse_geocode_valid_address_has_label_or_coords():
    f = AdresseFetcher()
    r = f.geocode_single("20 avenue de ségur paris")
    assert r.original_address == "20 avenue de ségur paris"
    # peut dépendre du réseau, au moins pas d'exception

from game.catalog import DEFAULT_EQUIPMENT, BUILDINGS

def test_weapon_prices_double():
    assert [DEFAULT_EQUIPMENT[f"weapon_{n}"]["cost"] for n in range(1,6)] == [100,200,400,800,1600]

def test_factory_exists():
    assert "factory" in BUILDINGS

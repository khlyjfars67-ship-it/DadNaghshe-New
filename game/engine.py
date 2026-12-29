class GameEngine:
    def __init__(self):
        self.players = {}
        self.countries = {}

    def get_status(self):
        return {
            "players": len(self.players),
            "countries": len(self.countries)
        }

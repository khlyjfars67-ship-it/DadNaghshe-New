class GameEngine:
    def __init__(self):
        self.players = {}
        self.countries = {}
        self.wars = {}
        self.buildings = {}
        self.equipment = {}

    def add_player(self, username, country):
        if username in self.players:
            return False

        self.players[username] = {
            "country": country,
            "money": 10000,
            "industry": 500,
            "army": 100,
            "food": 1000,
            "oil": 500
        }

        return True

    def get_player(self, username):
        return self.players.get(username)

    def build(self, username, building, money_cost, industry_cost):
        player = self.get_player(username)

        if not player:
            return False

        if player["money"] < money_cost:
            return False

        if player["industry"] < industry_cost:
            return False
                    player["money"] -= money_cost
        player["industry"] -= industry_cost

        self.buildings.setdefault(username, []).append(building)
        return True

    def declare_war(self, attacker, defender):
        if attacker == defender:
            return False

        self.wars.setdefault(attacker, set()).add(defender)
        return True

    def can_attack(self, attacker, defender):
        return defender in self.wars.get(attacker, set())

    def get_status(self):
        return {
            "players": len(self.players),
            "countries": len(self.countries)
        }

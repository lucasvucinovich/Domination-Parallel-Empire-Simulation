import json

class CountryBorder:
    def __init__(self, country_name, border_coordinates):
        self.country_name = country_name
        self.border_coordinates = border_coordinates

    @classmethod
    def from_json(cls, json_data):
        """Create a CountryBorder instance from JSON data."""
        country_name = json_data["country"]
        border_coordinates = json_data["border_coordinates"]
        return cls(country_name, border_coordinates)

    def get_coordinates(self):
        """Returns the list of border coordinates."""
        return self.border_coordinates

    def __str__(self):
        """String representation of the country and its borders."""
        coordinates_str = ",\n".join([f"  {{'lat': {coord['lat']}, 'lon': {coord['lon']}}}" for coord in self.border_coordinates])
        return f"{self.country_name} Border Coordinates:\n[\n{coordinates_str}\n]"


class ContinentBorder:
    def __init__(self, continent_name, border_coordinates):
        self.continent_name = continent_name
        self.border_coordinates = border_coordinates

    @classmethod
    def from_json(cls, json_data):
        """Create a ContinentBorder instance from JSON data."""
        continent_name = json_data["continent"]
        border_coordinates = json_data["border_coordinates"]
        return cls(continent_name, border_coordinates)

    def get_coordinates(self):
        """Returns the list of border coordinates."""
        return self.border_coordinates

    def __str__(self):
        """String representation of the continent and its borders."""
        coordinates_str = ",\n".join(
            [f"  {{'lat': {coord['lat']}, 'lon': {coord['lon']}}}" for coord in self.border_coordinates]
        )
        return f"{self.continent_name} Border Coordinates:\n[\n{coordinates_str}\n]"

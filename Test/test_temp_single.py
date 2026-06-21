from temperature_api import TemperatureAPI

api = TemperatureAPI(
    "192.168.1.104"
)

temp = api.get_temperature(
    576,
    325
)

print(temp)
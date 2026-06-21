from temperature_api import TemperatureAPI

api = TemperatureAPI(
    "192.168.1.104"
)

stats = api.get_roi_statistics(

    100,
    100,

    200,
    200,

    step=20
)

print(stats)
from temperature_api import TemperatureAPI

api = TemperatureAPI(
    "192.168.1.104"
)

temps = api.get_multiple_temperatures(

    [

        (576,325),

        (586,325),

        (596,325)

    ]

)

print(temps)
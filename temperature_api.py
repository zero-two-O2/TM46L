import requests


class TemperatureAPI:

    def __init__(self, ip):

        self.ip = ip

        self.base_url = (
            f"http://{ip}/temp/data/points/get/"
        )

        self.emissivity = 0.95

        self.background_temp = 21.11111111111111

        self.transmission_coeff = 1

    # ----------------------------------------
    # Single Point Temperature
    # ----------------------------------------

    def get_temperature(self, x, y):

        try:

            url = (
                f"{self.base_url}"
                f"?em={self.emissivity}"
                f"&bgTempC={self.background_temp}"
                f"&trCorrCoeff={self.transmission_coeff}"
                f"&p0={x},{y}"
            )

            r = requests.get(url, timeout=3)

            data = r.json()

            return data["p_temps"][0]["p0"]

        except Exception as e:

            print(
                f"Temperature Error: {e}"
            )

            return None

    # ----------------------------------------
    # Multiple Point Temperatures
    # ----------------------------------------

    def get_multiple_temperatures(
        self,
        points
    ):

        try:

            url = (
                f"{self.base_url}"
                f"?em={self.emissivity}"
                f"&bgTempC={self.background_temp}"
                f"&trCorrCoeff={self.transmission_coeff}"
            )

            for idx, (x, y) in enumerate(points):

                url += (
                    f"&p{idx}={x},{y}"
                )

            r = requests.get(
                url,
                timeout=5
            )

            data = r.json()

            temps = []

            for item in data["p_temps"]:

                key = list(item.keys())[0]

                temps.append(
                    float(item[key])
                )

            return temps

        except Exception as e:

            print(
                f"Multi Temp Error: {e}"
            )

            return []

    # ----------------------------------------
    # ROI Statistics
    # ----------------------------------------

    def get_roi_statistics(
        self,
        x1,
        y1,
        x2,
        y2,
        step=20
    ):

        points = []

        for y in range(
            min(y1, y2),
            max(y1, y2),
            step
        ):

            for x in range(
                min(x1, x2),
                max(x1, x2),
                step
            ):

                points.append(
                    (x, y)
                )

        temps = self.get_multiple_temperatures(
            points
        )

        if len(temps) == 0:

            return None

        return {

            "min": min(temps),

            "max": max(temps),

            "avg": (
                sum(temps)
                / len(temps)
            ),

            "count": len(temps)
        }
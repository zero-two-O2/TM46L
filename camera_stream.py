import requests
import cv2
import numpy as np
import threading


class MJPEGStream:

    def __init__(self, url):

        self.url = url

        self.frame = None

        self.running = False

        self.thread = None

    def start(self):

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._update,
            daemon=True
        )

        self.thread.start()

    def stop(self):

        self.running = False

    def get_frame(self):

        return self.frame

    def _update(self):

        try:

            response = requests.get(
                self.url,
                stream=True,
                timeout=10
            )

            bytes_data = b""

            for chunk in response.iter_content(
                chunk_size=4096
            ):

                if not self.running:
                    break

                bytes_data += chunk

                a = bytes_data.find(b'\xff\xd8')
                b = bytes_data.find(b'\xff\xd9')

                if a != -1 and b != -1:

                    jpg = bytes_data[a:b + 2]

                    bytes_data = bytes_data[b + 2:]

                    frame = cv2.imdecode(
                        np.frombuffer(
                            jpg,
                            dtype=np.uint8
                        ),
                        cv2.IMREAD_COLOR
                    )

                    if frame is not None:
                        self.frame = frame

        except Exception as e:

            print(
                f"Stream Error [{self.url}] : {e}"
            )


class FlukeCamera:

    def __init__(self, ip):

        self.ip = ip

        self.thermal_url = (
            f"http://{ip}:55000/www/camera/ir"
        )

        self.visible_url = (
            f"http://{ip}:55000/www/camera/vi"
        )

        self.thermal_stream = MJPEGStream(
            self.thermal_url
        )

        self.visible_stream = MJPEGStream(
            self.visible_url
        )

    def start(self):

        self.thermal_stream.start()

        self.visible_stream.start()

    def stop(self):

        self.thermal_stream.stop()

        self.visible_stream.stop()

    def get_thermal_frame(self):

        return self.thermal_stream.get_frame()

    def get_visible_frame(self):

        return self.visible_stream.get_frame()
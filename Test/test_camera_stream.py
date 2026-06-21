import cv2

from camera_stream import FlukeCamera


camera = FlukeCamera(
    "192.168.1.104"
)

camera.start()

while True:

    thermal = camera.get_thermal_frame()

    visible = camera.get_visible_frame()

    if thermal is not None:

        cv2.imshow(
            "Thermal",
            thermal
        )

    if visible is not None:

        cv2.imshow(
            "Visible",
            visible
        )

    key = cv2.waitKey(1)

    if key == ord('q'):
        break

camera.stop()

cv2.destroyAllWindows()
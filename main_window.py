import sys
import cv2
import os

from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QHBoxLayout,
    QVBoxLayout
)

from PyQt5.QtCore import (
    Qt,
    QTimer
)

from PyQt5.QtGui import (
    QImage,
    QPixmap
)

from camera_stream import FlukeCamera
from temperature_api import TemperatureAPI
from roi_manager import ROIManager
from ThermalWidget import ThermalWidget


class MainWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.camera = FlukeCamera(
            "192.168.1.104"
        )

        self.temp_api = TemperatureAPI(
            "192.168.1.104"
        )

        self.roi_manager = ROIManager()

        self.mouse_x = 320
        self.mouse_y = 240

        self.current_temp = "--"

        self.selected_roi_id = None

        self.camera.start()

        self.setup_ui()

        # -----------------------------
        # Frame Timer
        # -----------------------------

        self.frame_timer = QTimer()

        self.frame_timer.timeout.connect(
            self.update_frames
        )

        self.frame_timer.start(30)

        # -----------------------------
        # Cursor Temperature Timer
        # -----------------------------

        self.temp_timer = QTimer()

        self.temp_timer.timeout.connect(
            self.update_temperature
        )

        self.temp_timer.start(200)

        # -----------------------------
        # ROI Temperature Timer
        # -----------------------------

        self.roi_timer = QTimer()

        self.roi_timer.timeout.connect(
            self.update_roi_temperatures
        )

        self.roi_timer.start(3000)

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def setup_ui(self):

        self.setWindowTitle(
            "Fluke Thermal Inspector"
        )

        self.resize(
            1500,
            800
        )

        self.thermal_widget = ThermalWidget()

        self.visible_label = QLabel()

        self.visible_label.setAlignment(
            Qt.AlignCenter
        )

        self.info_label = QLabel(
            "Temp : --"
        )

        self.save_btn = QPushButton(
            "Save Image"
        )

        self.clear_btn = QPushButton(
            "Clear ROI"
        )

        self.delete_btn = QPushButton(
            "Delete Selected ROI"
        )

        self.save_btn.clicked.connect(
            self.save_image
        )

        self.clear_btn.clicked.connect(
            self.clear_roi
        )

        self.delete_btn.clicked.connect(
            self.delete_selected_roi
        )

        image_layout = QHBoxLayout()

        image_layout.addWidget(
            self.thermal_widget
        )

        image_layout.addWidget(
            self.visible_label
        )

        button_layout = QHBoxLayout()

        button_layout.addWidget(
            self.save_btn
        )

        button_layout.addWidget(
            self.clear_btn
        )

        button_layout.addWidget(
            self.delete_btn
        )

        main_layout = QVBoxLayout()

        main_layout.addLayout(
            image_layout
        )

        main_layout.addWidget(
            self.info_label
        )

        main_layout.addLayout(
            button_layout
        )

        self.setLayout(
            main_layout
        )

        self.thermal_widget.cursorMoved.connect(
            self.on_cursor_move
        )

        self.thermal_widget.roiCreated.connect(
            self.on_roi_created
        )

        self.thermal_widget.roiSelected.connect(
            self.on_roi_selected
        )

    # --------------------------------------------------
    # Cursor Tracking
    # --------------------------------------------------

    def on_cursor_move(
        self,
        x,
        y
    ):

        self.mouse_x = x
        self.mouse_y = y

    # --------------------------------------------------
    # ROI Selected
    # --------------------------------------------------

    def on_roi_selected(
        self,
        roi_id
    ):

        self.selected_roi_id = roi_id

        print(
            f"Selected ROI {roi_id}"
        )

    # --------------------------------------------------
    # ROI Created
    # --------------------------------------------------

    def on_roi_created(
        self,
        x1,
        y1,
        x2,
        y2
    ):

        roi = self.roi_manager.add_roi(

            x1,
            y1,

            x2,
            y2

        )

        print(
            f"Created ROI {roi.roi_id}"
        )

        stats = self.temp_api.get_roi_statistics(

            x1,
            y1,

            x2,
            y2,

            step=20

        )

        if stats:

            self.roi_manager.update_roi_stats(

                roi.roi_id,

                stats["min"],

                stats["max"],

                stats["avg"]

            )

        self.thermal_widget.update_rois(
            self.roi_manager.get_rois()
        )

    # --------------------------------------------------
    # Update ROI Temperatures
    # --------------------------------------------------

    def update_roi_temperatures(
        self
    ):

        rois = self.roi_manager.get_rois()

        for roi in rois:

            stats = self.temp_api.get_roi_statistics(

                roi.x1,
                roi.y1,

                roi.x2,
                roi.y2,

                step=20

            )

            if stats:

                self.roi_manager.update_roi_stats(

                    roi.roi_id,

                    stats["min"],

                    stats["max"],

                    stats["avg"]

                )

        self.thermal_widget.update_rois(
            self.roi_manager.get_rois()
        )

    # --------------------------------------------------
    # OpenCV -> Pixmap
    # --------------------------------------------------

    def cv_to_pixmap(
        self,
        frame
    ):

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        h, w, ch = rgb.shape

        bytes_per_line = ch * w

        image = QImage(

            rgb.data,

            w,
            h,

            bytes_per_line,

            QImage.Format_RGB888

        )

        return QPixmap.fromImage(
            image
        )

    # --------------------------------------------------
    # Update Frames
    # --------------------------------------------------

    def update_frames(self):

        thermal = (
            self.camera.get_thermal_frame()
        )

        visible = (
            self.camera.get_visible_frame()
        )

        if thermal is not None:

            pixmap = self.cv_to_pixmap(
                thermal
            )

            self.thermal_widget.set_frame(
                pixmap,
                thermal
            )

            self.thermal_widget.update_rois(
                self.roi_manager.get_rois()
            )

        if visible is not None:

            pixmap = self.cv_to_pixmap(
                visible
            )

            self.visible_label.setPixmap(
                pixmap
            )

    # --------------------------------------------------
    # Cursor Temperature
    # --------------------------------------------------

    def update_temperature(self):

        try:

            temp = self.temp_api.get_temperature(

                self.mouse_x,
                self.mouse_y

            )

            if temp is not None:

                self.current_temp = (
                    f"{temp:.1f} C"
                )

                self.info_label.setText(

                    f"X : {self.mouse_x}    "
                    f"Y : {self.mouse_y}    "
                    f"Temp : {self.current_temp}    "
                    f"ROIs : {self.roi_manager.count()}"

                )

        except Exception as e:

            print(
                "Temperature Error:",
                e
            )

    # --------------------------------------------------
    # Save Image
    # --------------------------------------------------

    def save_image(
        self
    ):

        os.makedirs(
            "snapshots",
            exist_ok=True
        )

        filename = (

            "snapshots/"

            +

            datetime.now().strftime(
                "thermal_%Y%m%d_%H%M%S.png"
            )

        )

        self.thermal_widget.grab().save(
            filename
        )

        print(
            f"Saved : {filename}"
        )

    # --------------------------------------------------
    # Clear ROI
    # --------------------------------------------------

    def clear_roi(
        self
    ):

        self.roi_manager.clear_all()

        self.selected_roi_id = None

        self.thermal_widget.update_rois(
            self.roi_manager.get_rois()
        )

    # --------------------------------------------------
    # Delete Selected ROI
    # --------------------------------------------------

    def delete_selected_roi(
        self
    ):

        if self.selected_roi_id is None:

            return

        self.roi_manager.delete_roi(
            self.selected_roi_id
        )

        self.selected_roi_id = None

        self.thermal_widget.update_rois(
            self.roi_manager.get_rois()
        )

    # --------------------------------------------------
    # Close
    # --------------------------------------------------

    def closeEvent(
        self,
        event
    ):

        self.camera.stop()

        event.accept()


if __name__ == "__main__":

    app = QApplication(
        sys.argv
    )

    window = MainWindow()

    window.show()

    sys.exit(
        app.exec_()
    )
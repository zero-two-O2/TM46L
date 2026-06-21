from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import (
    QPainter,
    QColor,
    QPen,
    QFont
)


class ThermalWidget(QLabel):

    cursorMoved = pyqtSignal(int, int)

    roiCreated = pyqtSignal(
        int,
        int,
        int,
        int
    )

    roiSelected = pyqtSignal(int)

    def __init__(self):

        super().__init__()

        self.setMouseTracking(True)

        self.mouse_x = 0
        self.mouse_y = 0

        self.dragging = False

        self.start_x = 0
        self.start_y = 0

        self.end_x = 0
        self.end_y = 0

        self.frame = None

        self.rois = []

    # --------------------------------------------------
    # Frame Update
    # --------------------------------------------------

    def set_frame(
        self,
        pixmap,
        frame
    ):

        self.frame = frame

        self.setPixmap(
            pixmap
        )

        self.update()

    # --------------------------------------------------
    # ROI Update
    # --------------------------------------------------

    def update_rois(
        self,
        rois
    ):

        self.rois = rois

        self.update()

    # --------------------------------------------------
    # Mouse Move
    # --------------------------------------------------

    def mouseMoveEvent(
        self,
        event
    ):

        self.mouse_x = event.x()

        self.mouse_y = event.y()

        self.cursorMoved.emit(
            self.mouse_x,
            self.mouse_y
        )

        if self.dragging:

            self.end_x = event.x()

            self.end_y = event.y()

        self.update()

    # --------------------------------------------------
    # Mouse Press
    # --------------------------------------------------

    def mousePressEvent(
        self,
        event
    ):

        if event.button() != Qt.LeftButton:
            return

        click_x = event.x()
        click_y = event.y()

        # ROI Selection

        selected_roi = None

        for roi in self.rois:

            roi.selected = False

            if roi.contains(
                click_x,
                click_y
            ):

                roi.selected = True

                selected_roi = roi

        if selected_roi is not None:

            self.roiSelected.emit(
                selected_roi.roi_id
            )

            self.update()

            return

        # ROI Creation

        self.dragging = True

        self.start_x = click_x
        self.start_y = click_y

        self.end_x = click_x
        self.end_y = click_y

    # --------------------------------------------------
    # Mouse Release
    # --------------------------------------------------

    def mouseReleaseEvent(
        self,
        event
    ):

        if event.button() != Qt.LeftButton:
            return

        if not self.dragging:
            return

        self.dragging = False

        x1 = self.start_x
        y1 = self.start_y

        x2 = self.end_x
        y2 = self.end_y

        if abs(x2 - x1) > 10 and abs(y2 - y1) > 10:

            self.roiCreated.emit(
                x1,
                y1,
                x2,
                y2
            )

        self.update()

    # --------------------------------------------------
    # Paint Overlay
    # --------------------------------------------------

    def paintEvent(
        self,
        event
    ):

        super().paintEvent(event)

        painter = QPainter(self)

        # -----------------------------
        # Cursor
        # -----------------------------

        painter.setPen(

            QPen(
                QColor(
                    255,
                    255,
                    255
                ),
                2
            )

        )

        painter.drawLine(

            self.mouse_x - 10,
            self.mouse_y,

            self.mouse_x + 10,
            self.mouse_y

        )

        painter.drawLine(

            self.mouse_x,
            self.mouse_y - 10,

            self.mouse_x,
            self.mouse_y + 10

        )

        # -----------------------------
        # ROI Display
        # -----------------------------

        painter.setFont(
            QFont(
                "Arial",
                10
            )
        )

        for roi in self.rois:

            if roi.selected:

                color = QColor(
                    0,
                    255,
                    0
                )

            else:

                color = QColor(
                    0,
                    255,
                    255
                )

            painter.setPen(
                QPen(
                    color,
                    2
                )
            )

            x = min(
                roi.x1,
                roi.x2
            )

            y = min(
                roi.y1,
                roi.y2
            )

            w = abs(
                roi.x2 - roi.x1
            )

            h = abs(
                roi.y2 - roi.y1
            )

            painter.drawRect(
                x,
                y,
                w,
                h
            )

            label = (
                f"{roi.name}\n"
                f"Min: {roi.min_temp:.1f} C\n"
                f"Max: {roi.max_temp:.1f} C\n"
                f"Avg: {roi.avg_temp:.1f} C"
            )

            painter.drawText(
                x + 5,
                y + 15,
                label
            )

        # -----------------------------
        # ROI Creation Preview
        # -----------------------------

        if self.dragging:

            painter.setPen(

                QPen(
                    QColor(
                        255,
                        0,
                        0
                    ),
                    2
                )

            )

            x = min(
                self.start_x,
                self.end_x
            )

            y = min(
                self.start_y,
                self.end_y
            )

            w = abs(
                self.end_x - self.start_x
            )

            h = abs(
                self.end_y - self.start_y
            )

            painter.drawRect(
                x,
                y,
                w,
                h
            )
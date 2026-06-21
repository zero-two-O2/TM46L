from dataclasses import dataclass


@dataclass
class ROI:

    roi_id: int

    x1: int
    y1: int

    x2: int
    y2: int

    min_temp: float = 0.0
    max_temp: float = 0.0
    avg_temp: float = 0.0

    selected: bool = False

    name: str = ""

    def width(self):

        return abs(self.x2 - self.x1)

    def height(self):

        return abs(self.y2 - self.y1)

    def contains(self, x, y):

        return (
            min(self.x1, self.x2) <= x <= max(self.x1, self.x2)
            and
            min(self.y1, self.y2) <= y <= max(self.y1, self.y2)
        )


class ROIManager:

    def __init__(self):

        self.rois = []

        self.next_id = 1

    # -----------------------------
    # Create ROI
    # -----------------------------

    def add_roi(
        self,
        x1,
        y1,
        x2,
        y2
    ):

        roi = ROI(

            roi_id=self.next_id,

            x1=x1,
            y1=y1,

            x2=x2,
            y2=y2,

            name=f"ROI {self.next_id}"
        )

        self.rois.append(roi)

        self.next_id += 1

        return roi

    # -----------------------------
    # Delete ROI
    # -----------------------------

    def delete_roi(self, roi_id):

        self.rois = [

            roi

            for roi in self.rois

            if roi.roi_id != roi_id

        ]

    # -----------------------------
    # Delete All
    # -----------------------------

    def clear_all(self):

        self.rois.clear()

    # -----------------------------
    # Get All
    # -----------------------------

    def get_rois(self):

        return self.rois

    # -----------------------------
    # Select ROI
    # -----------------------------

    def select_roi(self, x, y):

        selected = None

        for roi in self.rois:

            roi.selected = False

            if roi.contains(x, y):

                roi.selected = True

                selected = roi

        return selected

    # -----------------------------
    # Rename ROI
    # -----------------------------

    def rename_roi(
        self,
        roi_id,
        new_name
    ):

        for roi in self.rois:

            if roi.roi_id == roi_id:

                roi.name = new_name

                break

    # -----------------------------
    # Update Temperature
    # -----------------------------

    def update_roi_stats(

        self,

        roi_id,

        min_temp,

        max_temp,

        avg_temp

    ):

        for roi in self.rois:

            if roi.roi_id == roi_id:

                roi.min_temp = min_temp

                roi.max_temp = max_temp

                roi.avg_temp = avg_temp

                return

    # -----------------------------
    # ROI Count
    # -----------------------------

    def count(self):

        return len(self.rois)
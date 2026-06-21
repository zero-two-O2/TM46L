from roi_manager import ROIManager

manager = ROIManager()

manager.add_roi(

    100,
    100,

    300,
    250
)

manager.add_roi(

    400,
    120,

    550,
    260
)

print(

    "ROI Count:",

    manager.count()

)

for roi in manager.get_rois():

    print()

    print(roi)

    print(

        "Width:",

        roi.width()

    )

    print(

        "Height:",

        roi.height()

    )
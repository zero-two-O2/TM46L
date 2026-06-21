# Fluke Thermal Inspector

This project is a Python-based thermal monitoring and inspection application developed for the **Fluke ThermoView TV46** thermal camera. The software directly communicates with the camera using its HTTP API and provides a real-time graphical interface for thermal analysis without requiring Fluke ThermoView software.

The application captures both **thermal** and **visible camera streams** and displays them side-by-side in a PyQt5 GUI. Users can move the cursor over the thermal image to view the live temperature of any pixel in real time.

A major feature of the application is the ability to create multiple **Regions of Interest (ROI)** on the thermal image. For each ROI, the software calculates and displays:

* Minimum Temperature
* Maximum Temperature
* Average Temperature

The ROI information is shown directly on the image for easier inspection and analysis.

## Main Features

* Real-time thermal camera feed
* Real-time visible camera feed
* Live cursor temperature detection
* Multiple ROI creation and monitoring
* Automatic ROI temperature updates
* ROI selection and deletion
* Save annotated thermal snapshots

## Project Structure

* `camera_stream.py` → Handles thermal and visible video streams from camera
* `temperature_api.py` → Communicates with camera temperature API
* `roi_manager.py` → Manages ROI creation, storage, and updates
* `ThermalWidget.py` → Handles thermal image display and ROI drawing
* `main_window.py` → Main PyQt GUI application

## Workflow

1. Connect to Fluke thermal camera
2. Capture thermal and visible streams
3. Read pixel temperatures using camera API
4. Create ROI for thermal analysis
5. Calculate ROI temperature statistics
6. Display results in GUI and save snapshots

This software is designed for thermal inspection, monitoring, and industrial temperature analysis applications.

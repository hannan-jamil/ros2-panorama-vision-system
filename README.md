# Panoramic Vision System (ROS 2)

This repository contains a ROS 2-based implementation of a **360° panoramic vision system** using multiple camera streams and real-time image stitching.

## Overview

The system uses four cameras (front, back, left, right) placed at a common optical center to generate a continuous panoramic image. The output is processed using OpenCV and published as a ROS 2 topic.

## Features

* Multi-camera integration in Gazebo
* Real-time image stitching
* Perspective-based alignment
* Seam blending
* ROS 2 topic-based architecture

## ROS Topics

Input topics:

```
/pano_front/image_raw
/pano_back/image_raw
/pano_left/image_raw
/pano_right/image_raw
```

Output topic:

```
/panorama/full
```

## How to Run

Launch your robot simulation:

```bash
ros2 launch <your_package> <your_launch>.py
or
ros2 launch your_simulation_package your_launch_file.launch.py
```

Run the panoramic node:

```bash
python3 scripts/panorama_360.py
```

View output:

```bash
rqt_image_view
```

Select:

```
/panorama/full
```

## Example Output

![Panorama Output](images/panorama_output.png)

## Project Structure

- `scripts/` → Panorama stitching node  
- `urdf_patch/` → Camera configuration for Gazebo  
- `docs/` → Detailed implementation report  
- `images/` → Output visualization  

## Notes

* Cameras must share the same origin to avoid parallax errors
* Blending parameters can be tuned in the script
* Designed for real-time performance in ROS 2 environments

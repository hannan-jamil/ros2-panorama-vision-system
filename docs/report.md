# 360° Panoramic Vision Integration for Rover Perception

## Deliverable 4 – Multimodal Sensors for Optimized Path Planning

---

## 1. Overview

This phase of the project focuses on completing the rover’s perception system by integrating a **panoramic vision module** into the existing sensor setup. Prior to this stage, the rover already had a working **3D LiDAR** for spatial mapping and an **IMU** for motion and orientation tracking. However, there was still a missing component: **full visual awareness of the environment**.

A single camera or even a stereo pair is not sufficient for real-world navigation tasks, especially in complex or unknown environments. The goal here was therefore to design and implement a system that allows the rover to “see” in all directions simultaneously using a **360-degree panoramic image** generated from multiple cameras.

This work is part of **Deliverable 4**, which emphasizes multimodal sensor integration rather than theoretical research. The focus is on **implementation, validation, and usability** within a simulation pipeline.

---

## 2. Motivation and Practical Need

In real robotic systems, perception is never based on a single sensor. Each sensor has limitations:

* LiDAR provides accurate distance but lacks texture and visual context
* IMU provides motion data but no environmental awareness
* Cameras provide rich visual information but limited field of view

To overcome these limitations, modern systems combine them. The panoramic camera specifically addresses a key issue:

> A rover cannot make reliable navigation decisions if it cannot see its surroundings.

With a panoramic system:

* The rover gains full situational awareness
* Blind spots are eliminated
* Visual data complements LiDAR scans

This approach closely resembles real-world systems used in:

* Autonomous vehicles (multi-camera surround view)
* Planetary rovers (multi-camera mast systems)
* Inspection robots and surveillance platforms

---

## 3. System Design Approach

Instead of using a fisheye or wide-angle camera (which introduces distortion), a **multi-camera configuration** was used.

Four cameras were mounted virtually in Gazebo:

* Front-facing
* Rear-facing
* Left-facing
* Right-facing

A key design decision — and one of the most important lessons in this project — was ensuring that all cameras share the **same physical origin (optical center)**.

Initially, the cameras were placed slightly apart, which caused severe stitching issues. Objects appeared misaligned, and the final panoramic image looked broken. This happened due to **parallax error**, where each camera observes the same object from a different position.

The issue was resolved by placing all cameras at the exact same coordinates and only changing their orientation (yaw). This ensures that all images are geometrically consistent and can be stitched properly.

---

## 📷 [PLACEHOLDER: Camera Cone Visualization]

*(Insert image showing all camera frustums originating from one point)*

---

## 4. ROS 2 Integration and Data Flow

Each camera is connected to ROS 2 using the Gazebo camera plugin and publishes its image stream independently.

The following topics are used:

* `/pano_front/image_raw`
* `/pano_back/image_raw`
* `/pano_left/image_raw`
* `/pano_right/image_raw`

A custom ROS 2 node subscribes to all four topics and processes them to generate a single panoramic output:

* `/panorama/full`

---

## 5. Panoramic Image Generation Process

The panoramic image is not created using complex feature-matching algorithms. Instead, a **lightweight, real-time approach** is used to maintain performance.

The process works as follows:

First, images from all four cameras are received. Since ROS callbacks are asynchronous, a synchronization strategy is required. Instead of using heavy synchronization tools, a simple and effective method is used: the stitching process is triggered only when the **back camera frame arrives**, assuming the others have already updated.

All images are then resized to a common resolution. To make the panorama visually compact and reduce gaps, the width of each image is compressed slightly. This step helps bring the camera views closer together.

Next, a perspective transformation is applied to each image. This creates a slight curvature, mimicking the effect of a cylindrical projection and making the transition between images more natural.

After this, the images are stitched together using **overlapping regions**. Instead of hard boundaries, overlapping areas are blended using weighted averaging. This significantly reduces visible seams.

Finally, black regions introduced by transformation are removed by detecting valid pixel regions and cropping the output image.

---

## 📷 [PLACEHOLDER: Final Panoramic Output]

*(Insert stitched image from rqt_image_view)*

---

## 6. Running and Visualizing the System

To launch the rover with all sensors:

```bash
ros2 launch suparco_rover spawn_rover.launch.py
```

To run the panoramic stitching node:

```bash
python3 ~/nav_ws/src/suparco_rover/scripts/panorama_360.py
```

To visualize the output:

```bash
rqt_image_view
```

Then select:

```
/panorama/full
```

---

## 7. Parameter Tuning and Customization

The system allows tuning of several parameters depending on the use case.

For example, the spacing between camera views can be controlled using a scaling factor in the code:

```python
scale = 0.6
```

Reducing this value makes the images appear closer, improving continuity.

Blending smoothness can be adjusted using overlap width:

```python
overlap = 80
```

Increasing overlap improves smoothness but slightly increases computation.

The warp transformation can also be modified to control curvature. This affects how “panoramic” the output appears.

These parameters allow the system to be tuned for:

* Visual clarity
* Performance
* Real-time constraints

---

## 8. Observations and Results

After corrections and tuning, the system produces a stable panoramic output in real time. The transition between camera views is smooth, and the rover can observe its entire surroundings continuously.

Some minor imperfections still exist at the boundaries between images, but these are acceptable for a simulation-level implementation.

The system performs reliably during rover movement and teleoperation, maintaining a consistent panoramic feed.

---

## 📷 [PLACEHOLDER: Teleoperation + Panorama View]

*(Insert recording screenshot showing rover movement with live panorama)*

---

## 9. Relation to Real Hardware Systems

This setup closely resembles real-world multi-camera systems used in:

* Tesla Autopilot (surround cameras)
* Mars rovers (multi-directional camera rigs)
* Mobile robots with 360° perception systems

In real hardware:

* Cameras are calibrated precisely
* Synchronization is hardware-based
* Stitching uses advanced algorithms (feature matching)

The current implementation is a simplified but functionally similar version suitable for simulation and prototyping.

---

## 10. Limitations

While the system works effectively, it is important to acknowledge its limitations.

The stitching is not mathematically perfect, as it does not use feature-based alignment. The projection is approximate, and minor seams may still be visible. Additionally, the synchronization method is simple and may not be ideal for high-speed scenarios.

However, these limitations are acceptable given the goal of this deliverable, which is implementation and integration rather than perfection.

---

## 11. Conclusion

This work completes the visual perception component of the rover by successfully integrating a panoramic vision system into the existing multimodal framework.

With LiDAR, IMU, and panoramic vision working together, the rover now has a comprehensive understanding of its environment. This significantly improves its capability for navigation, obstacle avoidance, and future path planning tasks.

This milestone demonstrates not only sensor integration but also practical problem-solving in robotics perception systems.

---

## Final Remark

At this stage, the rover is no longer relying on isolated sensors. It now operates with a **combined perception pipeline**, which is a fundamental requirement for real-world autonomous systems.

---


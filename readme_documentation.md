# Documentation for visualization of EV Powertrain

An interactive 3D visualization of an electric vehicle (EV) powertrain, developed using **Unity, C# and Blender Python**.

This project visualizes the main components of an electric vehicle and explains how electrical energy flows from the battery to the electric motors and wheels. It also demonstrates DC fast charging and regenerative braking through animated power-flow sequences.

---

## 1. Project Overview

The purpose of this project is to create a 3D visualization that makes the operation of an electric vehicle powertrain easier to understand.

The visualization includes the main EV components, their functions, and the energy flow between them.

The project uses two main development stages:

- **Unity and C#:** Used to procedurally create the 3D electric vehicle model and its components.
- **Blender and Python:** Used to prepare the power-flow animation, animate the vehicle systems, display information labels, and render the final video.

The final result is an animated visualization of the EV powertrain, including driving, charging, and regenerative braking.

## 2. Project Objectives

The main objectives are:

- Create a 3D visualization of an electric vehicle powertrain.
- Identify and explain the main EV components.
- Demonstrate how electrical energy is transferred from the battery to the motors.
- Visualize the operation of front and rear electric motors.
- Demonstrate DC fast charging.
- Explain regenerative braking and energy recovery.
- Include engineering calculations related to battery capacity, motor torque, charging current, and energy recovery.
- Create an educational animation that explains EV powertrain operation.

## 3. Technologies Used

| Technology | Purpose |
|------------|---------|
| Unity | 3D model creation and scene setup |
| C# | Procedural generation of EV components |
| Blender | 3D scene preparation and animation |
| Python | Power-flow animation and automation |
| GitHub | Source code management and project documentation |

## 4. Project Architecture

The project follows a two-stage workflow.

### Stage 1: Unity – 3D Model Creation

Unity is used to create the electric vehicle model and its individual components.

The C# script `PolestarBuilder.cs` generates the required objects in the Unity scene.

The generated model includes:

- Battery pack
- Front and rear inverters
- Front and rear electric motors
- Reduction gears
- Differentials
- Drive shafts
- Wheels
- Charging components
- Cooling system components

### Stage 2: Blender – Animation and Visualization

The model is prepared in Blender for the power-flow animation.

The Blender Python script controls:

- Power-flow paths and animation timing
- Component highlighting
- Wheel rotation
- Driving and regenerative braking sequences
- DC charging visualization
- Information labels
- Camera and scene settings
- Final video rendering

### Overall Workflow

```text
Unity
  |
  v
PolestarBuilder.cs
  |
  v
3D EV Model Creation
  |
  v
Prepare / Export Model for Blender
  |
  v
Blender
  |
  v
EV_Power_Flow.py
  |
  v
Power Flow Animation
  |
  v
Video Rendering
  |
  v
Final EV Powertrain Visualization
```

**Note:** The Unity-generated model must be prepared and made available in Blender before running the animation script. The Python script relies on the required model objects being present in the Blender scene.

---

# 5. Installation and Requirements

## 5.1 Requirements

Before starting the project, make sure the following software is installed:

- A computer running Windows, macOS, or Linux.
- Unity Hub.
- Unity Editor (project version: **[Add Unity version]**).
- Blender (version: **[Add Blender version]**).
- `PolestarBuilder.cs`.
- `EV_Power_Flow.py`.
- The required project assets and 3D model files.

The Unity script searches for the Universal Render Pipeline (URP) Lit shader and falls back to the Built-in Standard shader if URP is not available.

## 5.2 Installing Unity

1. Download Unity Hub from [https://unity.com/download](https://unity.com/download).
2. Install Unity Hub.
3. Sign in with a Unity account.
4. Activate an appropriate Unity license.
5. Open the **Installs** section.
6. Install the Unity Editor version required by the project.
7. Create or open a Unity project.

## 5.3 Installing Blender

1. Visit [https://www.blender.org/download/](https://www.blender.org/download/).
2. Download Blender for your operating system.
3. Install and open Blender.
4. Prepare the exported Unity model or the corresponding Blender project file.

---

# 6. Unity Project Setup

## 6.1 Creating a Unity Project

1. Open Unity Hub.
2. Select **New Project**.
3. Choose a 3D template (URP or Built-in).
4. Enter a project name.
5. Select a location for the project.
6. Click **Create Project**.

## 6.2 Adding the C# Script

1. Open the Unity Project window.
2. Navigate to the `Assets` folder.
3. Create a new folder named `Scripts`.
4. Copy `PolestarBuilder.cs` into the `Scripts` folder.
5. Wait for Unity to compile the script.
6. Open the Console window and check that there are no compilation errors.

**Important:** The filename must match the class name `PolestarBuilder`.

## 6.3 Setting Up the Scene

1. In the Hierarchy, right-click and select **Create Empty**.
2. Rename the GameObject to `PolestarCar`.
3. Set its Transform position to `(0, 0, 0)`.
4. Select the `PolestarCar` object.
5. Click **Add Component** in the Inspector.
6. Search for `PolestarBuilder`.
7. Add the component.
8. Save the scene.

## 6.4 Running the Unity Project

1. Press the **Play** button at the top of the Unity Editor.
2. The script generates the EV model when the scene runs.
3. Switch between Scene View and Game View to inspect the model.
4. Select `PolestarCar` to access the script settings in the Inspector.
5. Adjust available settings if needed.
6. Press Play again to stop the scene.

**Note:** Changes made to Inspector values during Play mode are not normally saved when Play mode ends.

---

# 7. Blender Project Setup

## 7.1 Preparing the Model

1. Open the Blender project or create a new Blender scene.
2. Import or prepare the EV model generated in Unity.
3. Check that the required EV components are available.
4. Verify that the object names match the names expected by the Python script.
5. Save the Blender project.

## 7.2 Adding the Python Script

1. Open Blender.
2. Select the **Scripting** workspace.
3. Open the Text Editor.
4. Click **Open** and select `EV_Power_Flow.py`, or create a new text file and paste the script.
5. Save the script.
6. Review the animation and rendering settings.

## 7.3 Running the Python Script

1. Make sure the required EV model is loaded in the scene.
2. Open `EV_Power_Flow.py` in the Text Editor.
3. Check that the required objects are available.
4. Click **Run Script**.
5. Wait for Blender to create the animation and power-flow paths.
6. Use the Timeline to preview the animation.
7. Check the component highlights, labels, wheel rotation, and power-flow directions.

**Important:** Running the script in an empty Blender scene may produce errors because the script depends on objects from the EV model.

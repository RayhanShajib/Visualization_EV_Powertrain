# Documentation for visualization of EV Powertrain

# Installation Process
Requirements
• A computer running Windows, macOS or Linux
• Unity Hub
• A Unity Editor version (project version: to be filled in)
• The script PolestarBuilder.cs
The script looks for the Universal Render Pipeline (URP) Lit shader and falls back to the Built-in Standard shader if URP is not present.
Steps
1.  Download Unity Hub from unity.com and install it.
2.  Sign in with a Unity account and activate a license.
3.  In Unity Hub, open Installs and add a Unity Editor version. A current long-term support (LTS) release is a sensible choice.
   
# How to Set Up
1.  In Unity Hub, create a new project using a 3D template (URP or Built-in).
2.  In the Project window, create a folder named Scripts under Assets.
3.  Copy PolestarBuilder.cs into that folder. The file name must match the class name, PolestarBuilder.
4.  Wait for Unity to compile, then check that the Console shows no errors.
5.  In the Hierarchy, right-click and choose Create Empty. Name it PolestarCar.
6.  Set its Transform position to (0, 0, 0).
7.  With the object selected, choose Add Component and add Polestar Builder.
8.  Save the scene.

# How to Run
1.  Press Play at the top of the Unity Editor. The model is built by the script, so the scene can look empty before this.
2.  Switch to the Game or Scene view to look at the car.
3.  Select PolestarCar and change the settings in the Inspector.
4.  Press Play again to stop. Changes made to the Inspector during Play mode are not saved.

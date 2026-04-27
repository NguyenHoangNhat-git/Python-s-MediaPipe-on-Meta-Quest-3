A roundabout way to use python to process data from meta quest 3:
- Screencast Meta Link to pc, also unity sends hand tracking data from Meta Quest 3 through sockets
- Python script reads the casting window's frames, and the hands' data. It then processes it them using python's MediaPipe and send back the results through sockets
- Unity then receives the results.


# 1. Installation
## a) Unity
- Install Unity Hub, inside install their latest editor
- Inside Unity Hub, go to 'Install' -> 'Manage' (On the right side of Unity version)
- Check 'Android Build Support' and both of its sub-modules, no need to check 'Microsoft Visual Studio Code' if u have another code editor already. Then click on Install.

- Install Meta Horizon Link and Meta Quest Developer Hub

## (optional) if you want to manually setup another project, otherwise skip this part

- Create a new project with the template 'Universal 3D'

- On the top menu, in 'Window > 'Package Management' >  Package Manager', in 'Sources' > 'My Assets', install 'Meta XR All-in-One SDK'. This include Meta-related packages AR development. If 'Meta XR All-in-One SDK' is not found, try searching for it on Meta's AssetStore online and 'Add to My Assets'


- In 'Hierarchy' on the left, delete 'Main Camera' and 'Directional Light'

- On the top menu:
    - In 'File' > 'Build Profiles' > 'Android', switch to Android
    - In 'Meta > Tools > Building Blocks', add : Passthrough Camera Access, Passthrough, Hand Tracking
    - In 'Edit' > 'Project Settings', in 'XR Plug-in Management': in the Android tab, check 'Occulus'; in the 'PC' tab, check 'Oculus' as well

- In 'Project', in 'Assets', right-click > create > folder, name it 'Scripts'. In there, 
    - 'Create' > 'MonoBehaviour Script' named 'QuestDataSender' (which sends data through socket to python), 'PythonFeedbackReceiver'(which receives results from python after processing) and 'BoundingBox'(experimental, which draws bounding box on the VR scene). Copy the given code to these 3 files. You can't just copy the files into the 'Scripts' folder somehow, you have to create MonoBehaviour Script then add the code.
    - In 'Hierarchy', 'Camera Rig' > 'Tracking Space', click on 'CenterEyeAnchor', drag the 'QuestDataSender' from 'Project' into the empty space below 'Add component' in the 'Inspector' (You can also add the code by dragging it to the 'CenterEyeAnchor' directly in the 'Hierarchy)
    - Still in 'Inspector', 'Left Hand' and 'Right Hand are now None. Go into 'Hierarchy', find 'Camera Rig' > 'Tracking Space' > 'LeftHandAnchor', drag 'Hand Tracking Left' to the 'Left Hand' in the 'Inspector'. In the same 'Inspector', also disable 'OVR Mesh Renderer' by unchecking the box on the left of it (this way, it doesnt render the overlay models of our hands in the quest). Do the same for the right hand.
    - Drag 'PythonFeedbackReceiver' from 'Project' into 'CenterEyeAnchor' as well.

- In 'Hierarchy', right-click > 3D object > Cube, name it 'Box'. Drag the BoundingBox script into it. In 'CenterEyeAnchor', notice that the 'Box Script' in 'Python Feedback Receiver (Script)' is None, drag the 'Box' object into it. In the 'Inspector' of 'Box', add Component > Line Renderer

## b) Python
### Setting up dependencies for Objectron(deprecated version of MediaPipe) for simple object pose estimation

```bash
conda create -n mp_objectron python=3.10 -y
conda activate mp_objectron
pip install mediapipe==0.10.5 opencv-python numpy mss pygetwindow pyrect
```
- Run test/test_old_mediapipe.py to check

### Setting up dependencies for hand landmarks detection with MediaPipe
```bash
conda create -n mq3 python=3.14.4 -y
conda activate mq3
pip install mediapipe opencv-python numpy mss pygetwindow pyrect
```

# 2. Run

- Add the 'MQ3 with Passthrough and Link' to Unity Hub
- Connect the Quest 3 to your PC through cable, ensure that you see the link menu (a menu in a white grid world)
- Open it and hit 'Play', the triangle button at the middle near the top
- Open 'Meta Quest Developer Hub', on 'Device Manager', in 'Device Actions', click 'start casting'
- For Python, for:
    - Hand landmarks: 
    ```bash
    conda activate mq3
    python receiver.py
    ```
    - Object pose estimation (the bounding box on the python window is quite accurate, but the bounding box on the quest is distorted, experimental): 
    ```bash
    conda activate mq_objectron
    python receiver_old.py
    ```
    The default model for this detects chairs only, you can change `model_name` in `receiver_old.py`, options are : 'Shoe', 'Chair', 'Cup', 'Camera'
- Place the python window and the casting window sit side by side. For the program to work, the casting window have to be fully visible on your PC (not minimized)

![alt text](image.png)
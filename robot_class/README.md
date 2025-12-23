**Overview**
- **Project:**: ROS2-based robot interaction stack (ASR, TTS, expression player, servo gestures).
- **Purpose:**: Provide voice recognition, speech synthesis, expression video playback and servo-based gestures for a robot.

**Quick Files**
- **ASR node:** `asr_node.py`
- **TTS node:** `tts_node.py`
- **Expression server:** `expression_server.py` (FastAPI + OpenCV player)
- **Gesture/Body control:** `body_control/` (includes `body_controller.py`, `gestures_node.py`, `uservo` wrappers)

**Setup (conda)**
1. Create and activate a conda environment (Python 3.12 recommended to match ROS/install):

```bash
conda create -n robot_class python=3.12 -y
conda activate robot_class
```

2. Install system packages (Ubuntu example):

```bash
sudo apt update
sudo apt install -y ffmpeg libsndfile1 portaudio19-dev libopencv-dev python3-opencv
```

3. Install Python deps from `requirements.txt`:

```bash
pip install -r requirements.txt
```

Notes:
- `rclpy` and ROS2 packages are provided by your ROS2 installation (do not pip-install `rclpy`).
- Some packages used here (e.g. `easy_asr_server`, `easy_tts_server`, `ten_vad`, `dashscope`, or `uservo`) may be custom or local packages; install/prepare them separately if not available via pip.

**Environment / .env**
- The project uses `python-dotenv`; you can create a `.env` at the repo root with variables. Example:

```text
# enable physical servos (set to "True" to enable hardware)
do_gesture=False
SERVO_PORT=/dev/ttyUSB0
SERVO_BAUDRATE=115200
RIGHT_ARM_SERVO_ID=101
LEFT_ARM_SERVO_ID=103
HEAD_ROTATE_SERVO_ID=104
HEAD_TILT_SERVO_ID=102
EXPRESSION_DEFAULT=neutral
EXPRESSION_SERVER_PORT=8001
# ASR/TTS specific envs if needed
RMS_THRESHOLD=0
```

**Run / Start order (recommended)**
- Source ROS2 and any local install overlay before running ROS nodes:

```bash
source install/local_setup.bash
# or: source /opt/ros/<ros2-distro>/setup.bash if not using overlay
```

- Start the expression (video) server (runs FastAPI + OpenCV fullscreen player):

```bash
python3 expression_server.py
```

- Start the TTS node (provides `tts_service` and publishes `tts_topic`):

```bash
python3 tts_node.py
```

- Start the ASR node (VAD + streaming ASR, publishes `/asr_result`):

```bash
python3 asr_node.py
```

- Start the gesture subscriber to listen on `gesture` topic (drives servos):

```bash
python3 body_control/gestures_node.py
```

Notes:
- If this code is installed as a ROS2 package (via `colcon build`), prefer `ros2 run <pkg> <node>`.
- For safety, keep `do_gesture=False` to avoid moving real servos until you confirm wiring and ranges.

**Common Topics / Services**
- `/asr_result` (topic, `std_msgs/String`): ASR text output from `asr_node.py`.
- `tts_service` and `tts_service_wait` (service, `service_define/srv/SetString`): request text to speak.
- `tts_topic` (topic): published TTS text events.
- `speech_interrupt` (topic): publish to interrupt ongoing TTS playback.
- `gesture` (topic): publish gesture commands (text) consumed by `gestures_node.py`.

**Safety & Testing Tips**
- Set `do_gesture=False` to run in a safe simulation/no-hardware mode.
- If you must test hardware, power servos safely and test small movements first.
- Verify audio devices (microphone/speaker) are accessible and working before running ASR/TTS.

**Troubleshooting**
- ImportError for `rclpy`: ensure ROS2 is installed and you sourced the correct `setup.bash`.
- Missing custom ASR/TTS modules: check whether `easy_asr_server`, `easy_tts_server` and `ten_vad` are provided externally or in your PYTHONPATH.

**Where to go next**
- I can generate a `ros2 launch` or simple shell script to start the common components together.
- I can also produce a `requirements.txt` (done) and a short `README` translation to English if needed.

---
Generated files:
- README: `README.md`
- Python deps list: `requirements.txt`

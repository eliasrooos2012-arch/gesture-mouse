Gesture_mouse

Move your cursor with your hand and click by pinching your thumb and index finger together.



Installation

```
git clone https://github.com/yourname/gesture_mouse.git
cd gesture_mouse
python -m venv venv
```

Linux / macOS — `source venv/bin/activate`
Windows — `venv\Scripts\activate`

```
pip install opencv-python mediapipe pyautogui numpy
python gesture_mouse.py
```

The hand model downloads automatically on first run.

Gestures

 Gesture  Action 

 Move hand  Cursor follows 
 Pinch thumb + index once  Left click 
 Pinch thumb + index twice fast  Right click 
 Q key  Quit 



Settings

Edit these at the top of `gesture_mouse.py`:

| Variable | Default | Effect |

| `CAM` | 0 | Camera index |
| `SPEED` | 8.0 | Cursor speed |
| `SMOOTH` | 0.4 | Smoothing (lower = smoother) |
| `DOUBLE_GAP` | 0.4 | Max seconds between two taps for double click |


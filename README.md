# TandemController

Several players, one controller.

TandemController merges every gamepad plugged into the computer into a single virtual
Xbox 360 controller, so several people can play any game together as if they were one
player, like the "Double Driver" mode of Trackmania Turbo:

- sticks and triggers are the **average** of all the real controllers,
- a button is pressed as soon as **one player** presses it.

Any controller supported by SDL works (Xbox, PlayStation, Switch Pro, most generic pads),
and different brands can be mixed.

## Running it on Windows

### 1. Install Python

Download Python 3 from [python.org](https://www.python.org/downloads/windows/) and run the
installer, checking **"Add python.exe to PATH"** on the first screen.

> Prefer the python.org installer over the Microsoft Store version: the Store version lives
> in a protected folder that is awkward to whitelist in HidHide (see below).

### 2. Install the dependencies

Open a terminal (PowerShell or Command Prompt) in this folder and run:

```
pip install vgamepad pygame
```

The first time, `vgamepad` launches the installer of the **ViGEmBus** driver, which creates
the virtual controller. Accept it and follow the steps. If it did not appear, install the
driver manually from the [ViGEmBus releases](https://github.com/nefarius/ViGEmBus/releases).

### 3. Run it

Plug in the controllers, then run:

```
python main.py
```

You should see one line per real controller, and no warning:

```
+ Xbox One Controller connected (1 controller(s))
+ PS4 Controller connected (2 controller(s))
Running. Press Ctrl+C to stop.
```

Controllers can also be plugged in and out while it runs. Press **Ctrl+C** to stop.

Start TandemController **before** the game, and keep the terminal open while playing.

### 4. Check that it works

Press `Win + R`, type `joy.cpl` and press Enter. This opens the Windows "Game Controllers"
panel. You should see your real controllers **plus** one extra "Controller (XBOX 360 For
Windows)": that is the virtual one. Select it, click **Properties**, and move the sticks on
the real controllers: the virtual one should follow their average.

## Hiding the real controllers from the game

At this point the game sees all the controllers: the real ones *and* the virtual one. Many
games simply listen to the first controller they find, which may be a real one. To fix it,
[HidHide](https://github.com/nefarius/HidHide) hides the real controllers from every program
except TandemController.

### 1. Install HidHide

Download the installer from the [HidHide releases](https://github.com/nefarius/HidHide/releases),
run it, and **restart the computer**.

### 2. Allow Python to see the hidden controllers

Find where Python is installed by running:

```
python -c "import sys; print(sys.executable)"
```

It prints something like `C:\Users\you\AppData\Local\Programs\Python\Python312\python.exe`.

Open **HidHide Configuration Client** from the Start menu, go to the **Applications** tab,
click **+** and select that `python.exe`.

> If you run TandemController from a virtual environment (venv), add both the `python.exe`
> of the venv and the one of the main Python installation, since the first one starts the second.

### 3. Hide the real controllers

In the **Devices** tab:

1. Check every **real** controller in the list. Do **not** check the virtual
   "Xbox 360 Controller" created by TandemController (it is usually listed as a
   ViGEm / virtual device).
2. Check **Enable device hiding** at the bottom.
3. Unplug and replug the real controllers so the change is applied.

### 4. Check that it works

Run `python main.py`, then open `joy.cpl` again. Since `joy.cpl` is not in the HidHide
whitelist, it now shows **only the virtual controller**, exactly what the game will see.
TandemController, which is whitelisted, still prints all the real controllers.

### Going back to normal

The hiding stays active after TandemController is closed, so the real controllers will not
work in other games or apps. When you are done, open HidHide Configuration Client and uncheck
**Enable device hiding** (and check it again before your next session).

## Troubleshooting

- **"Warning: the virtual controller was not detected"**: TandemController could not
  tell its own virtual controller apart from the real ones, and may average it in, which makes
  the inputs drift or feel sluggish. Try running it again; if it keeps happening, open an issue.
- **A real controller is not listed when starting**: it is not recognized as a game
  controller by SDL. Very old or unusual pads may need a mapping.
- **The game still reacts to a real controller**: make sure the controller is checked in
  HidHide, that "Enable device hiding" is on, and replug it.
- **Inputs are doubled or strange in Steam games**: Steam Input creates its own virtual
  controllers. Disable it for the game (Properties > Controller > "Disable Steam Input").

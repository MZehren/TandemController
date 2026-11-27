"""
TandemController: several players, one controller.

Every gamepad plugged into the computer is merged into a single virtual Xbox 360
controller that any game can use, like the "Double Driver" mode of Trackmania Turbo:
  - sticks and triggers are the average of all the real controllers,
  - a button is pressed as soon as one player presses it.

Requirements: Windows with the ViGEmBus driver (installed along with vgamepad), or Linux.
Tip: hide the real controllers from the game with HidHide, so that it only sees the virtual one.
"""

import os
import time

# Keep reading the controllers while the game window has the focus.
# This must be set before pygame is imported.
os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"

import pygame
from pygame._sdl2 import controller as sdl_controller
import vgamepad as vg

UPDATES_PER_SECOND = 250
VIRTUAL_PAD_DETECTION_TIMEOUT = 3  # seconds

# SDL reports sticks as integers in [-32768, 32767] and triggers in [0, 32767].
AXIS_MAX = 32767

# SDL gives the same names to the buttons of every controller brand,
# so a PlayStation "Cross" is CONTROLLER_BUTTON_A, just like an Xbox "A".
SDL_TO_XBOX_BUTTONS = {
    pygame.CONTROLLER_BUTTON_A: vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
    pygame.CONTROLLER_BUTTON_B: vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
    pygame.CONTROLLER_BUTTON_X: vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
    pygame.CONTROLLER_BUTTON_Y: vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
    pygame.CONTROLLER_BUTTON_LEFTSHOULDER: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
    pygame.CONTROLLER_BUTTON_RIGHTSHOULDER: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
    pygame.CONTROLLER_BUTTON_LEFTSTICK: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
    pygame.CONTROLLER_BUTTON_RIGHTSTICK: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
    pygame.CONTROLLER_BUTTON_BACK: vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
    pygame.CONTROLLER_BUTTON_START: vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
    pygame.CONTROLLER_BUTTON_GUIDE: vg.XUSB_BUTTON.XUSB_GAMEPAD_GUIDE,
    pygame.CONTROLLER_BUTTON_DPAD_UP: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_UP,
    pygame.CONTROLLER_BUTTON_DPAD_DOWN: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_DOWN,
    pygame.CONTROLLER_BUTTON_DPAD_LEFT: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_LEFT,
    pygame.CONTROLLER_BUTTON_DPAD_RIGHT: vg.XUSB_BUTTON.XUSB_GAMEPAD_DPAD_RIGHT,
}


def instance_id(pad):
    """Unique id of a controller, stable for as long as it stays plugged in."""
    return pad.as_joystick().get_instance_id()


def average_axis(pads, axis):
    """
    Average position of an axis over all the pads, as a float:
    in [-1, 1] for the sticks and in [0, 1] for the triggers.
    """
    if not pads:
        return 0.0
    positions = [max(-1.0, pad.get_axis(axis) / AXIS_MAX) for pad in pads]
    return sum(positions) / len(positions)


def is_pressed_by_anyone(pads, button):
    return any(pad.get_button(button) for pad in pads)


class TandemController:
    def __init__(self):
        pygame.init()
        sdl_controller.init()

        self.real_pads = {}  # instance id -> sdl_controller.Controller
        self.virtual_pad_id = None
        for device_index in range(sdl_controller.get_count()):
            if sdl_controller.is_controller(device_index):
                self.add_real_pad(device_index)

        self.virtual_pad = vg.VX360Gamepad()
        self.virtual_pad_id = self.wait_for_virtual_pad()
        self.running = True

    def wait_for_virtual_pad(self):
        """
        Find the instance id of our own virtual controller, so that it is never
        averaged with the real ones.

        It shows up like any other controller and has the same name as a real
        Xbox 360 pad, so we recognize it as the first new controller appearing
        right after it was created.
        """
        self.virtual_pad.update()
        deadline = time.monotonic() + VIRTUAL_PAD_DETECTION_TIMEOUT
        while time.monotonic() < deadline:
            for event in pygame.event.get(pygame.CONTROLLERDEVICEADDED):
                pad_id = instance_id(sdl_controller.Controller(event.device_index))
                if pad_id not in self.real_pads:
                    return pad_id
            time.sleep(0.05)

        print("Warning: the virtual controller was not detected. If it shows up later, it will be averaged in.")
        return None

    def add_real_pad(self, device_index):
        pad = sdl_controller.Controller(device_index)
        pad_id = instance_id(pad)
        if pad_id == self.virtual_pad_id or pad_id in self.real_pads:
            return

        self.real_pads[pad_id] = pad
        print(f"+ {pad.name} connected ({len(self.real_pads)} controller(s))")

    def remove_real_pad(self, pad_id):
        pad = self.real_pads.pop(pad_id, None)
        if pad is None:
            return

        print(f"- {pad.name} disconnected ({len(self.real_pads)} controller(s))")
        pad.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:  # sent by SDL on Ctrl+C
                self.running = False
            elif event.type == pygame.CONTROLLERDEVICEADDED:
                self.add_real_pad(event.device_index)
            elif event.type == pygame.CONTROLLERDEVICEREMOVED:
                self.remove_real_pad(event.instance_id)

    def update_virtual_pad(self):
        pads = list(self.real_pads.values())

        # The Y axes point down in SDL but up on the virtual Xbox controller.
        self.virtual_pad.left_joystick_float(
            x_value_float=average_axis(pads, pygame.CONTROLLER_AXIS_LEFTX),
            y_value_float=-average_axis(pads, pygame.CONTROLLER_AXIS_LEFTY),
        )
        self.virtual_pad.right_joystick_float(
            x_value_float=average_axis(pads, pygame.CONTROLLER_AXIS_RIGHTX),
            y_value_float=-average_axis(pads, pygame.CONTROLLER_AXIS_RIGHTY),
        )
        self.virtual_pad.left_trigger_float(
            value_float=average_axis(pads, pygame.CONTROLLER_AXIS_TRIGGERLEFT)
        )
        self.virtual_pad.right_trigger_float(
            value_float=average_axis(pads, pygame.CONTROLLER_AXIS_TRIGGERRIGHT)
        )

        for sdl_button, xbox_button in SDL_TO_XBOX_BUTTONS.items():
            if is_pressed_by_anyone(pads, sdl_button):
                self.virtual_pad.press_button(button=xbox_button)
            else:
                self.virtual_pad.release_button(button=xbox_button)

        self.virtual_pad.update()

    def run(self):
        print("Running. Press Ctrl+C to stop.")
        clock = pygame.time.Clock()
        try:
            while self.running:
                self.handle_events()
                self.update_virtual_pad()
                clock.tick(UPDATES_PER_SECOND)
        except KeyboardInterrupt:
            pass
        finally:
            pygame.quit()


if __name__ == "__main__":
    TandemController().run()

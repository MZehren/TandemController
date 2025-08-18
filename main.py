import pygame
import vgamepad as vg
import numpy as np


class TandemController:
    PYGAME_TO_VGAME_BUTTONS = {
        0: vg.XUSB_BUTTON.XUSB_GAMEPAD_A,
        1: vg.XUSB_BUTTON.XUSB_GAMEPAD_B,
        2: vg.XUSB_BUTTON.XUSB_GAMEPAD_X,
        3: vg.XUSB_BUTTON.XUSB_GAMEPAD_Y,
        4: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_SHOULDER,
        5: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_SHOULDER,
        6: vg.XUSB_BUTTON.XUSB_GAMEPAD_BACK,
        7: vg.XUSB_BUTTON.XUSB_GAMEPAD_START,
        8: vg.XUSB_BUTTON.XUSB_GAMEPAD_LEFT_THUMB,
        9: vg.XUSB_BUTTON.XUSB_GAMEPAD_RIGHT_THUMB,
    }

    def __init__(self):
        # Get real joystick
        pygame.init()
        pygame.joystick.init()
        self.joysticks = {}

        # Set virtual joystick
        self.virtualController = vg.VX360Gamepad()
        self.running = True

    def _on_axis_motion(self, event):
        """
        Map the pygame joystick to the virutal controller
        """
        if event.axis == 0 or event.axis == 1:
            self.virtualController.left_joystick_float(
                np.clip(np.mean([j.get_axis(0) for j in self.joysticks.values()]), -1, 1), np.clip(np.mean([j.get_axis(1) for j in self.joysticks.values()]) * -1, -1, 1)
            )
        elif event.axis == 2 or event.axis == 3:
            self.virtualController.right_joystick_float(
                np.clip(np.mean([j.get_axis(2) for j in self.joysticks.values()]), -1, 1), np.clip(np.mean([j.get_axis(3) for j in self.joysticks.values()]) * -1, -1, 1)
            )
        elif event.axis == 4:
            self.virtualController.left_trigger_float(np.clip(np.mean([j.get_axis(4) for j in self.joysticks.values()]) / 2 + 0.5, 0, 1))
        elif event.axis == 5:
            self.virtualController.right_trigger_float(np.clip(np.mean([j.get_axis(5) for j in self.joysticks.values()]) / 2 + 0.5, 0, 1))

    def _on_button_press(self, event, aggregation=np.max):

        if aggregation([j.get_button(event.button) for j in self.joysticks.values()]):
            self.virtualController.press_button(button=self.PYGAME_TO_VGAME_BUTTONS.get(event.button))
        else:
            self.virtualController.release_button(button=self.PYGAME_TO_VGAME_BUTTONS.get(event.button))

    def _on_device_added(self, event):
        joy = pygame.joystick.Joystick(event.device_index)
        joy.init()
        jid = joy.get_instance_id()
        if hasattr(joy, "get_name") and "Xbox 360 Controller" in joy.get_name():
            return
        self.joysticks[jid] = joy
        print(f"Joystick {jid} added.")

    def _on_device_removed(self, event):
        jid = event.instance_id
        if jid in self.joysticks:
            del self.joysticks[jid]
            print(f"Joystick {jid} removed.")

    def _on_quit(self, event):
        self.running = False

    def run(self):
        while self.running:
            flag = False
            for event in pygame.event.get():
                print(event)
                flag = True
                etype = event.type
                if etype == pygame.QUIT:
                    self._on_quit(event)
                elif etype == pygame.JOYAXISMOTION:
                    self._on_axis_motion(event)
                elif etype == pygame.JOYBUTTONDOWN:
                    self._on_button_press(event)
                elif etype == pygame.JOYBUTTONUP:
                    self._on_button_press(event)
                elif etype == pygame.JOYDEVICEADDED:
                    self._on_device_added(event)
                elif etype == pygame.JOYDEVICEREMOVED:
                    self._on_device_removed(event)

            if flag:
                self.virtualController.update()

        pygame.quit()


if __name__ == "__main__":
    TandemController().run()

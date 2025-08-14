import pygame
import vgamepad as vg


class TandemController:
    def __init__(self):
        pygame.init()
        pygame.joystick.init()

        self.joysticks = {}
        self.axis_states = {}
        self.button_states = {}

        self._init_joysticks()
        self.gamepad = vg.VX360Gamepad()
        self.running = True

    def _init_joysticks(self):
        self.joysticks.clear()
        self.axis_states.clear()
        self.button_states.clear()

        for i in range(pygame.joystick.get_count()):
            js = pygame.joystick.Joystick(i)
            js.init()
            jid = js.get_instance_id()
            self.joysticks[jid] = js
            self.axis_states[jid] = {ax: 0.0 for ax in range(js.get_numaxes())}
            self.button_states[jid] = {b: False for b in range(js.get_numbuttons())}
            print(f"Joystick {jid} initialized.")

    def _on_axis_motion(self, event):
        jid = event.instance_id
        if jid in self.axis_states:
            self.axis_states[jid][event.axis] = event.value

    def _on_button_down(self, event):
        jid = event.instance_id
        if jid in self.button_states:
            self.button_states[jid][event.button] = True

    def _on_button_up(self, event):
        jid = event.instance_id
        if jid in self.button_states:
            self.button_states[jid][event.button] = False

    def _on_device_added(self, event):
        joy = pygame.joystick.Joystick(event.device_index)
        joy.init()
        jid = joy.get_instance_id()
        self.joysticks[jid] = joy
        self.axis_states[jid] = {ax: 0.0 for ax in range(joy.get_numaxes())}
        self.button_states[jid] = {b: False for b in range(joy.get_numbuttons())}
        print(f"Joystick {jid} added.")

    def _on_device_removed(self, event):
        jid = event.instance_id
        if jid in self.joysticks:
            del self.joysticks[jid]
            del self.axis_states[jid]
            del self.button_states[jid]
            print(f"Joystick {jid} removed.")

    def _on_quit(self, event):
        self.running = False

    def _update_virtual_gamepad(self):
        if not self.joysticks:
            return

        x_vals = [axes.get(0, 0.0) for axes in self.axis_states.values()]
        y_vals = [axes.get(1, 0.0) for axes in self.axis_states.values()]
        avg_x = sum(x_vals) / len(x_vals)
        avg_y = sum(y_vals) / len(y_vals)

        self.gamepad.left_joystick_float(x_value=avg_x, y_value=avg_y)

        pressed = any(btns.get(0, False) for btns in self.button_states.values())
        if pressed:
            self.gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A)
        else:
            self.gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A)

        self.gamepad.update()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                etype = event.type
                if etype == pygame.QUIT:
                    self._on_quit(event)
                elif etype == pygame.JOYAXISMOTION:
                    self._on_axis_motion(event)
                elif etype == pygame.JOYBUTTONDOWN:
                    self._on_button_down(event)
                elif etype == pygame.JOYBUTTONUP:
                    self._on_button_up(event)
                elif etype == pygame.JOYDEVICEADDED:
                    self._on_device_added(event)
                elif etype == pygame.JOYDEVICEREMOVED:
                    self._on_device_removed(event)

            self._update_virtual_gamepad()

        pygame.quit()


if __name__ == "__main__":
    TandemController().run()

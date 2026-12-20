import pygame

FPS_MODE = "fps"
CLASSIC_MODE = "classic"
SPRINT_MULTIPLIER = 1.7


class InputHandler:
    def __init__(self, mode=FPS_MODE, mouse_sensitivity=0.003):
        self.mode = mode
        self.mouse_sensitivity = mouse_sensitivity
        self.mouse_locked = False

    def lock_mouse(self):
        pygame.event.set_grab(True)
        pygame.mouse.set_visible(False)
        pygame.mouse.get_rel()
        self.mouse_locked = True

    def unlock_mouse(self):
        pygame.event.set_grab(False)
        pygame.mouse.set_visible(True)
        self.mouse_locked = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.unlock_mouse()
        elif event.type == pygame.MOUSEBUTTONDOWN and self.mode == FPS_MODE:
            self.lock_mouse()

    def get_intent(self, player, dt):
        keys = pygame.key.get_pressed()

        if self.mode == FPS_MODE:
            forward = keys[pygame.K_w] - keys[pygame.K_s]
            strafe = keys[pygame.K_d] - keys[pygame.K_a]
            turn = 0.0
            if self.mouse_locked:
                mouse_dx, _ = pygame.mouse.get_rel()
                turn = mouse_dx * self.mouse_sensitivity
            turn += (keys[pygame.K_e] - keys[pygame.K_q]) * player.rotation_speed * dt  # YENI
        else:
            forward = keys[pygame.K_UP] - keys[pygame.K_DOWN]
            strafe = 0
            turn = (keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]) * player.rotation_speed * dt

        return forward, strafe, turn

    def get_speed_multiplier(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            return SPRINT_MULTIPLIER
        return 1.0
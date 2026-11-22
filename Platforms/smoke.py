"""Opt-in packaged test. Observe title and road pixels from the normal game loop."""
import json
from pathlib import Path
import sys

import pygame as pg


def install(edition):
    phone = sys.platform == "ios" or "--touch-preview" in sys.argv
    if phone:
        from phone_controls import PhoneControls
    original = edition == "Original"
    frames = 0
    title_seen = False
    flip = pg.display.flip

    def observe(surface):
        nonlocal frames, title_seen
        width, height = surface.get_size()
        if surface.get_at((width//2, height//2))[:3] == (131, 105, 83):
            frames += 1
            if frames >= 3 and title_seen:
                folder = Path.home() / "Documents" if sys.platform == "ios" else Path.cwd()
                # Desktop games may change their working directory to the read-only bundle.
                if sys.platform != "ios":
                    folder = report_folder
                (folder / "spider-smoke.json").write_text(json.dumps(
                    {"edition": edition, "menu": True, "road_frames": frames}))
                raise SystemExit(0)
        elif not title_seen:
            title_seen = True
            if not phone and not original:
                pg.event.post(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN, unicode="\r"))

    report_folder = Path.cwd()
    if phone:
        present = PhoneControls.present

        def phone_present(self):
            present(self)
            if self.scene == "menu" and not title_seen:
                x = self.viewport.centerx
                y = self.viewport.top + self.viewport.height * (.475 if original else .35)
                for event in (pg.FINGERDOWN, pg.FINGERUP):
                    pg.event.post(pg.event.Event(event, finger_id=7,
                        x=x/self.window.get_width(), y=y/self.window.get_height()))
            observe(self.canvas)
        PhoneControls.present = phone_present
    else:
        def desktop_present():
            flip()
            observe(pg.display.get_surface())
        pg.display.flip = desktop_present
        if original:
            pg.mouse.get_pos = lambda: (500, 380)
            pg.mouse.get_pressed = lambda *args: (title_seen, False, False)

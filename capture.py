"""Exécute un scénario dans un processus Stella2014 isolé."""
import base64
import ctypes as c
import json
import sys
from pathlib import Path


class Game(c.Structure):
    _fields_ = [("path", c.c_char_p), ("data", c.c_char_p),
                ("size", c.c_size_t), ("meta", c.c_char_p)]


def run(rom, shots, keys):
    core = c.CDLL(str(next(Path(".core").glob("*_libretro.*" + ("dylib" if sys.platform == "darwin" else "so"))).resolve()))
    callbacks = []
    frames, lines = {}, []

    def bind(name, result, args, fn):
        callbacks.append(c.CFUNCTYPE(result, *args)(fn))
        getattr(core, "retro_set_" + name)(callbacks[-1])

    def video(data, width, height, count):
        lines.append(count)
        if frame in shots:
            assert width == 160
            frames[frame] = base64.b64encode(c.string_at(data, width * height)).decode()

    uint = c.c_uint
    bind("environment", c.c_bool, [uint, c.c_void_p], lambda cmd, _: cmd == 10)
    bind("video_refresh", None, [c.c_void_p, uint, uint, c.c_size_t], video)
    bind("audio_sample_batch", c.c_size_t, [c.c_void_p, c.c_size_t], lambda _, n: n)
    bind("input_poll", None, [], lambda: None)
    bind("input_state", c.c_int16, [uint] * 4,
         lambda port, device, index, key: int(port == 0 and device == 1 and key in pressed))
    core.retro_init()
    game = Game(b"cart.a26", rom, len(rom), None)
    core.retro_load_game.restype = c.c_bool
    if not core.retro_load_game(c.byref(game)):
        raise SystemExit("Cartouche refusée par Stella")
    for frame in range(1, max(shots) + 1):
        pressed = {key for start, end, key in keys if start <= frame <= end}
        core.retro_run()
    if len(frames) != len(shots):
        raise SystemExit("Capture incomplète")
    core.retro_unload_game()
    core.retro_deinit()
    return {"frames": frames, "lines": lines}


if __name__ == "__main__":
    print(json.dumps(run(sys.stdin.buffer.read(), *json.loads(sys.argv[1]))))

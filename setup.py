"""Compile le cœur de capture local, depuis une archive vérifiée."""
import hashlib
import subprocess
from pathlib import Path

rev = "7d1361e407e63f29e52892655069e5fb4096e691"
archive = Path(".core.tar.gz")
if not archive.exists():
    subprocess.run(["curl", "-fLsS", "-o", archive,
                    f"https://codeload.github.com/libretro/stella2014-libretro/tar.gz/{rev}"], check=True)
if hashlib.sha256(archive.read_bytes()).hexdigest() != "c0f5e53f3c21e7760e434784634d44a02e57a30917da5279cfd3add4736afd82":
    raise SystemExit("Archive Stella2014 inattendue")
core = Path(".core")
core.mkdir(exist_ok=True)
subprocess.run(["tar", "xzf", archive, "-C", core, "--strip-components=1"], check=True)
src = core / "libretro.cxx"
old = "video_cb(frameBuffer, videoWidth, videoHeight, videoWidth * framePixelBytes);"
text = src.read_text()
if text.count(old) != 1:
    raise SystemExit("Interface vidéo inconnue")
# Protocole privé : indices TIA bruts, nombre de lignes dans le champ pitch.
src.write_text(text.replace(old, "video_cb(tia.currentFrameBuffer(), videoWidth, videoHeight, tia.scanlines());"))
subprocess.run(["make", "-j6"], cwd=core, check=True)

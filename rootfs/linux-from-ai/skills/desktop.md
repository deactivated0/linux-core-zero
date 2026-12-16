# Interface and desktop

Ask what should appear at boot: TTY/CLI, headless services, desktop, compositor/window manager, custom shell, kiosk or gaming interface. Ask Wayland/X11, toolkit preferences, graphical login vs TTY launch, desired accessibility, scaling and displays. Do not presume GTK, Qt, systemd or a specific DE.

For a graphical system resolve GPU kernel driver, firmware, userspace graphics stack (Mesa or verified vendor stack), DRM/KMS, EGL/OpenGL/Vulkan and compatible display protocol. Check compositor/DE requirements, seat/session and permissions, D-Bus where required, input, fonts, audio (ALSA/PipeWire or chosen stack), network UI, login, launcher, panel, notifications, portals, clipboard, screenshots, screen locking and optional XWayland. A compositor alone is not a full desktop. Respect the user's chosen components and explain missing interfaces.

For gaming check GPU feature support, 64/32-bit userspace where required, game runtime/Proton/Wine if chosen, controller/audio, CPU policy and required library versions. Verify game/platform compatibility independently; a kernel or Secure Boot setup does not guarantee anti-cheat or game support. Never claim FPS increases without measurements from the installed system.

Record mandatory vs optional services and applications. Leave unnecessary GUI/audio components out of a headless or CLI build. See [compatibility](compatibility.md).

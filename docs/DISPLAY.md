# Console display

The UEFI x86_64 kernel requests `video=efifb:auto` in its built-in command line. The EFI stub chooses the largest GOP mode offered by the firmware. ARM64 uses the same default when the EFI loader supplies no command line.

The BIOS images ask GRUB to retain its selected graphics mode and include the VESA framebuffer driver. BIOS support varies by video firmware. Serial consoles have no monitor resolution.

Run `display` to see the terminal dimensions, framebuffer virtual size and any connected DRM modes exposed by the kernel. Virtual framebuffer dimensions can differ from the physical display mode.

## Native resolution

The highest firmware mode is not guaranteed to match the panel's native mode. LCZ keeps its default kernel small and does not include a full set of GPU-specific DRM drivers or EDID tools. Some firmware exposes only a limited mode list. Use your firmware display settings where available or build a kernel with the appropriate GPU driver for native mode setting.

On UEFI x86, a bootloader can append an explicit option such as `video=efifb:1920x1080` when that mode is offered. Do not assume the mode exists. ARM64 firmware boot arguments may replace the default. A serial terminal's size is controlled by the terminal on the other end.

The display command is read-only. Physical display behavior has not been verified in CI.

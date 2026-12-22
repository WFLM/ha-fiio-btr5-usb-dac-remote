# FiiO BTR5 USB DAC Remote for Home Assistant

Volume Up and Volume Down buttons for a FiiO BTR5 2021 that's plugged into a
computer as a USB DAC. They change the volume on the BTR5 itself, over
Bluetooth, so Home Assistant can run on another machine.

I keep the computer's volume at 100% and adjust it on the DAC, but the
BTR5's own buttons are small and unresponsive. Hence this integration.

It works only while the BTR5 is connected over USB and selected as the
computer's audio output, not while it plays from a Bluetooth source. It
can't show the volume or set an exact level either: I found no command for
that, only for stepping up or down.

This is an unofficial project based on reverse engineering, not affiliated
with FiiO.

## Installation

You need:

- A Bluetooth Classic adapter on the Home Assistant host, in range of the
  BTR5. In Docker, the container needs `network_mode: host`.
- `sdptool` in the environment Home Assistant runs in. The official image
  has it. Home Assistant OS uses the same image and should work, but I
  haven't tested it there.

Connect the BTR5 over USB and select it as the audio output, then:

1. In **Settings → Marketplace** (HACS before Home Assistant 2026.11),
   search for "FiiO BTR5 USB DAC Remote" and install it. If it isn't listed,
   add `https://github.com/WFLM/ha-fiio-btr5-usb-dac-remote` as a custom
   repository (category: Integration).
2. Restart Home Assistant.
3. In **Settings → Devices & Services**, the BTR5 usually shows up as
   discovered. If not, click **Add Integration**, choose "FiiO BTR5 USB DAC
   Remote" and pick your BTR5 or enter its Bluetooth MAC address.

To find the MAC address, press the BTR5's pairing button (the long one), run
`bluetoothctl scan on` on the Home Assistant host and look for a line like
`Device 00:00:5E:00:53:01 FiiO BTR5`.

## Settings

They're on the device page, next to the buttons.

- **Step Size**: volume steps per press, 1 to 60. The default is 1.
- **Debounce Window**: presses within this time of each other are sent
  together, 0.1 to 5 seconds. The default is 0.5 seconds. With Stay Connected
  on, 0.1 works well.
- **Stay Connected**: keeps the Bluetooth connection open, so presses take
  effect faster. On by default. It also keeps the BTR5 from turning itself
  off when idle, which drains the battery if it isn't on USB.

The Connection Status sensor shows the state of that connection, or
"One-time" when Stay Connected is off. It can say "Connected" for up to 10
minutes after the BTR5 is gone, until the next check.

If the connection turns out to be broken when you press a button, the
integration tries to reconnect for about 30 seconds and then sends that
press, so it can take effect up to a minute late. Other presses that wait
longer than 10 seconds are dropped, so the volume doesn't jump later.

## Troubleshooting

**The buttons do nothing after the BTR5 was turned off and on.** Turn it on,
press its pairing button (the long one), and connect it to USB without
waiting for pairing to finish. Home Assistant doesn't need a restart.

**The log says "Connection refused", even after a power cycle.** If nothing
else is connected to the BTR5, reset it:

1. If you paired it with the Home Assistant host, remove the pairing there:
   `bluetoothctl remove AA:BB:CC:DD:EE:FF`.
2. Hold the power button for at least 10 seconds. Turning it off and on the
   normal way isn't enough.
3. If that doesn't help, turn the BTR5 on and hold both volume buttons for
   about 10 seconds until it turns off, then turn it back on. This is a full
   reset, so you'll have to pair your other devices again.

# Using Linux

AIPC OS brings the mainline Linux 7.x kernel to the Anyka AK7802 platform, with userspace provided by AOSC's [Afterglow](https://aosc.io/afterglow).

AIPC OS doesn't currently include a desktop environment. You can use Linux from the command line.

## First boot and login

On the `Launch` page of the AIPC OS boot menu, select `Linux` and press Enter.

> [!NOTE]
> `Linux (recovery mode)` is for troubleshooting in rescue mode. For normal use, select `Linux`.

On the first boot, the system will automatically expand the root partition to fill the remaining space on the SD card and create a 256 MB swap file.

Wait for the login prompt, then log in with the following credentials:

- Username: `root`
- Password: `root`

Nothing will appear on the screen as you type your password. This is normal.

Once you've logged in, try running:

```sh
fastfetch
```

You're now running modern Linux on an AIPC with just 64 MB of RAM.

## Setting up a user account

We recommend changing the default password for `root` before connecting to a network:

```sh
passwd
```

For everyday use, we recommend creating a regular user account. We'll use `aipc` as an example here, but you can choose your own username.

```sh
useradd -m -G wheel -s /bin/bash aipc
passwd aipc
```

This user is also a member of the `wheel` group, so you can use `sudo` to run commands that require administrator privileges.

## Connecting to a network

The system uses NetworkManager to manage network connections.

### Ethernet

Plug an Ethernet cable into your device. In most cases, the system will obtain an IP address automatically via DHCP, with no further configuration needed.

### Wi-Fi

Run the following command to open NetworkManager's configuration interface:

```sh
nmtui
```

Select `Activate a connection`, find the Wi-Fi network you want to join, and press Enter. Enter the password when prompted.

If you prefer the command line, you can also use `nmcli` to list nearby Wi-Fi networks:

```sh
nmcli device wifi list
```

To connect to a network, run:

```sh
nmcli --ask device wifi connect "Network name"
```

### Finding your IP address

Once connected, run the following command to find your device's IP address:

```sh
ip a
```

Under the Ethernet or Wi-Fi interface you're using, look for a line beginning with `inet`. For example:

```text
inet 192.168.1.100/24
```

In this example, `192.168.1.100` is your device's IP address on the local network. You'll need it to connect over SSH in the next section.

## Connecting over SSH

The built-in keyboard isn't particularly comfortable to use. If you have another computer handy, we recommend using SSH to access your device.

On your device, run the following command to start the SSH service and enable it at boot:

```sh
systemctl enable --now sshd
```

On another computer connected to the same local network, open a terminal and log in to your device using the regular user account you created earlier:

```sh
ssh aipc@192.168.1.100
```

Replace `aipc` with your username and `192.168.1.100` with your device's IP address.

> [!NOTE]
> By default, SSH doesn't allow password-based login as `root`.

## Shutting down and restarting

As with any other computer running Linux, shut down your device properly when you're done. Cutting the power without shutting down first can damage the filesystem.

To shut down:

```sh
sudo poweroff
```

> [!NOTE]
> When powered over USB, your device can't turn itself off, and you may see some error messages on the screen after shutting down. This is normal, and it's now safe to unplug the USB cable. If the cable stays plugged in, your device will restart after about 30 seconds.

To restart:

```sh
sudo reboot
```

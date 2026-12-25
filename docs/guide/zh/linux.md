# 使用Linux

AIPC OS将Linux 7.x主线内核移植到了安凯AK7802平台，并采用安同开源社区的[星霞OS](https://aosc.io/afterglow)（Afterglow）作为Linux用户空间。

目前，AIPC OS尚未提供桌面环境，你可以通过命令行使用Linux。

## 首次启动与登录

在AIPC OS启动菜单的`Launch`页面中选中`Linux`，按Enter启动。

> [!NOTE]
> `Linux (recovery mode)`用于在系统出现故障时进入救援模式，正常使用时请选择`Linux`。

首次启动时，系统会自动扩展根分区，利用SD卡上的剩余空间，并创建一个256 MB的交换文件。

等待屏幕出现登录提示，使用以下账户登录：

- 用户名：`root`
- 密码：`root`

输入密码时，屏幕上不会显示任何字符，这是正常现象。

登录成功后，不妨先运行一下：

```sh
fastfetch
```

现在，你已经在一台只有64 MB内存的AIPC上运行起了现代Linux。

## 设置用户账户

我们建议在连接网络之前，先修改`root`账户的默认密码：

```sh
passwd
```

日常使用时，建议另外创建一个普通用户。以下以用户名`aipc`为例，你可以将其替换为自己的用户名。

```sh
useradd -m -G wheel -s /bin/bash aipc
passwd aipc
```

这个用户同时属于`wheel`组，需要管理员权限时，可以使用`sudo`执行命令。

## 连接网络

系统使用NetworkManager管理网络连接。

### 有线网络

将网线插入AIPC的以太网接口即可。通常情况下，系统会自动通过DHCP获取IP地址，无需额外配置。

### 无线网络

运行以下命令，打开NetworkManager的配置界面：

```sh
nmtui
```

选择`Activate a connection`，找到要连接的Wi-Fi网络，按Enter并根据提示输入密码。

如果你更习惯使用命令行，也可以使用`nmcli`查看附近的无线网络：

```sh
nmcli device wifi list
```

连接到指定的无线网络：

```sh
nmcli --ask device wifi connect "Wi-Fi名称"
```

### 查看IP地址

连接网络后，执行以下命令查看AIPC的IP地址：

```sh
ip a
```

在对应的有线或无线网卡下，找到`inet`开头的一行。例如：

```text
inet 192.168.1.100/24
```

其中的`192.168.1.100`就是AIPC在局域网中的IP地址。接下来通过SSH连接时会用到它。

## 通过SSH连接

AIPC的内置键盘使用起来较为不便。如果你附近还有另一台电脑，我们建议通过SSH使用AIPC。

在AIPC上执行以下命令，启动SSH服务并设置为开机自动启动：

```sh
systemctl enable --now sshd
```

在连接到同一局域网的另一台电脑上打开终端，使用刚才创建的普通用户登录AIPC：

```sh
ssh aipc@192.168.1.100
```

请将`aipc`和`192.168.1.100`分别替换为你的用户名和AIPC的实际IP地址。

> [!NOTE]
> SSH默认不允许使用`root`账户通过密码登录。

## 关机与重启

和其他运行Linux的电脑一样，使用完毕后应正常关机，避免直接断电造成文件系统损坏。

关机：

```sh
sudo poweroff
```

> [!NOTE]
> 通过USB数据线供电时，设备无法自行切断电源，关机后屏幕上可能会出现一些报错信息。这是正常现象，此时可以安全拔下USB数据线。若继续供电，设备会在约30秒后自动重启。

重启：

```sh
sudo reboot
```

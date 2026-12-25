# 更新AIPC OS

AIPC OS与星霞OS（Afterglow）分别维护，更新方式也有所不同。

- **AIPC OS**：包括启动菜单、Linux内核、Windows CE自制固件和DOOM等，通过本项目发布的更新包进行更新。
- **星霞OS**：包括Linux系统中的应用程序、系统工具和运行库等，通过包管理器`apt`进行更新。

两者可以独立更新，无需等待对方发布新版本。

## 更新AIPC OS

当AIPC OS发布新版本时，你可以直接更新SD卡上的文件，无需重新写入完整镜像。

更新不会影响Linux中的个人文件和系统配置，也会保留自定义启动项以及此前保存的NAND备份。

1. 从[GitHub Releases](https://github.com/CatMe0w/aipc-os/releases/latest)下载最新版本的`aipc-os-update.zip`。
2. 如果正在运行Linux，请先正常关机。将SD卡从AIPC中取出，插入电脑读卡器。
3. 打开SD卡上的`AIPCBOOT`分区。
4. 将`aipc-os-update.zip`中的全部文件解压到`AIPCBOOT`分区的根目录。遇到同名文件时，选择全部替换。
5. 安全弹出SD卡，将其插回AIPC。

> [!NOTE]
> 请勿使用`aipc-os-sdcard.img.xz`进行更新。重新写入完整镜像会清空SD卡上的全部数据。

## 更新星霞OS

如果你使用Linux，也可以随时通过星霞OS的包管理器更新系统中的软件包。

启动Linux并连接网络后，执行以下命令即可更新系统中的软件包：

```sh
sudo apt update && sudo apt full-upgrade
```

> [!NOTE]
> AIPC使用的Linux内核由AIPC OS项目维护，不会随星霞OS的软件包一同更新。如需更新内核，请使用上文介绍的AIPC OS更新包。

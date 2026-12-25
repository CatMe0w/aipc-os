# Identifying your device

AIPC OS supports devices powered by the Anyka AK7802 processor, including the Zenithink ZT-N670 and the Disgo 3000.

Around 2009, many 7-inch Windows CE netbooks shared the same plastic housing, even though the hardware inside varied considerably. Even different production runs of the same model could use an AK7802, a WM8505, or another processor entirely. You can't reliably identify the hardware from the appearance, branding, or labels on the case alone.

Before you begin, you'll need to check which processor your device has.

In China, these netbooks were marketed as the "AIPC", a name we've adopted for this project. Throughout this guide, we'll refer to compatible netbooks as the AIPC.

## Checking the processor in Windows CE

1. Turn on your device and wait for the Windows CE desktop to appear.
2. Go to `Start > Settings > Control Panel > System`.
3. On the `General` tab, look for the `Processor` field.
   - If it contains `AKARM`, `AKCHIP`, or `AK7802` (e.g. `AKARM, ARM920-AKCHIP`, `AKARM, ARM926-AKCHIP`, or `ARM926-AK7802`), your device has an AK7802 and is compatible with AIPC OS. You can continue to the next step.
   - If it mentions `WM8505`, VIA, or WonderMedia, your device has a WonderMedia WM8505. See the note below.
   - If it lists another processor, we can't yet confirm whether your device is compatible with AIPC OS. Please don't proceed for now.

> [!TIP]
> **If your device has a WM8505**
>
> AIPC OS doesn't support this processor, but WM8505-based netbooks have a Linux distribution of their own called [WMT OS](https://wmt-os.org/).

## If your device no longer boots into Windows CE

We don't currently know of a reliable way to identify the processor without opening the case. If you'd like to check the chip yourself, [this video](https://www.youtube.com/watch?v=Oewc4Zi_t5E) shows you how to disassemble the device.

If you've confirmed that your device has an AK7802, you can still use AIPC OS even if the original system is damaged. Continue with this guide and choose the USB boot method when you reach that step.

## Known models

The following models and OEM designations have been used for netbooks with the AK7802:

- Zenithink ZT-N670
- Disgo 3000 (Disgo Netbrowser 3000)
- Augen E-Go OE-A736 (this specific model only)
- CnM Book / CnM Book Silver (CNMB/7S/E2)
- Jay-tech Mini-Netbook (early Windows CE 5.0 units only)
- Sylvania Netbook (a small number of units; most use the WM8505)
- FirstView PC703 (excluding the PC-706)
- Other common OEM and rebranded models include EPC-702, GCX-L-001, 7" WiFi SmartBook, and VNet Netbook.

TV shopping ads in China often offered these netbooks for free with the purchase of a wireless modem. The devices themselves typically carried no branding at all.

Use this list as a reference only. Always check the processor in Windows CE or inspect the chip itself to confirm compatibility.

If you're shopping for a secondhand device, a listed CPU speed of 248 to 266 MHz or references to `anyka` in the accompanying documentation or flashing tools can also provide useful clues.

## Next steps

If your device has an AK7802, continue to [Preparing the SD card](prepare-sd-card.md).

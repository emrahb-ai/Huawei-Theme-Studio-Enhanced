# Huawei Theme Studio Enhanced

Unofficial, reversible local patches for Huawei Theme Studio **11.0.20.310** (application version 20.310.0), **HWHD09 / Smart / Galileo**, as used for the Huawei Watch GT 6 Pro.

These patches extend the editor, not the watch firmware. They operate on an existing local installation and require exact compatible file hashes. No Huawei installer, complete app.asar, firmware, watch-face artwork or HWT files are distributed here. This project is independent of Huawei.

## Patch collection

| Patch | Purpose | Validation status |
|---|---|---|
| [V1](patches/V1-Sleep-Profile/) | Sleep Duration (357) and Sleep Ratio (143) | User confirmed duration appears in editor |
| [V2](patches/V2-Sleep-Decimal/) | Fractional sleep duration, decimal point and hour-unit resources; experimental compiler mapping | User confirmed resource fields and decimal preview with V3 |
| [V3](patches/V3-Sleep-Preview/) | Health simulation controls for sleep duration and ratio | User confirmed dynamic preview works |
| [V4](patches/V4-CombinedRes-Alignment/) | Preserve Combined Res alignment through visibility toggles and redraws | User confirmed visibility-toggle issue resolved |
| [V5](patches/V5-Advanced-Features/) | Additional value types from existing local device profiles | Local profile tests recorded; GUI/export/watch validation pending |

Original per-patch test reports are retained as historical records; later user-reported GUI results are summarized above. Successful editor preview does not establish successful HWT export or firmware compatibility.

## Installation (Windows)

Requirements: Python 3.9+, compatible local Theme Studio installation, sufficient free space for backups (allow at least 600 MB for V2; more for subsequent app.asar backups). Keep each patch folder intact. Close Theme Studio completely, including background processes, before each step. Drag the installation folder onto the relevant BAT script. Use the full V1 mode, not ratio-only, for the cumulative chain.

| Order | Check first (where available) | Apply | Undo |
|---|---|---|---|
| V1-Sleep-Profile | `—` | `Sleep_Enable.bat` | `Sleep_Restore.bat` |
| V2-Sleep-Decimal | `Sleep_Decimal_Check.bat` | `Sleep_Decimal_Enable.bat` | `Sleep_Decimal_Restore.bat` |
| V3-Sleep-Preview | `Sleep_Preview_Check.bat` | `Sleep_Preview_Enable.bat` | `Sleep_Preview_Restore.bat` |
| V4-CombinedRes-Alignment | `CombinedRes_Alignment_Check.bat` | `CombinedRes_Alignment_Enable.bat` | `CombinedRes_Alignment_Restore.bat` |
| V5-Advanced-Features | `Advanced_Check.bat` | `Advanced_Enable.bat` | `Advanced_Restore.bat` |

Apply in ascending order (V1 → V5). Do not apply an earlier patch over a later one. Restore in reverse order (V5 → V1); retain all backups. If a hash check fails, stop rather than forcing a patch. For WinError 5, close the editor and try an elevated terminal if needed.

V5 includes a conservative mode (`Advanced_Enable_Conservative.bat`) that skips six inferred draw-type associations. The full V5 profile adds 19 codes relative to V2 (154 total). Existing complication providers and graph layers are preserved, not newly activated. Direct watch transfer is not included.

## Test and export

For sleep preview, import a source HWT retaining decimal/unit resources, select a sleep-enabled custom container option, then vary Sleep Duration (h) and Sleep Ratio in Health. Test visibility toggles for Combined Res. The V2 `Sleep_Export_Check.bat` can audit the exported HWT; it is not a watch compatibility test.

Actual device installation, export fidelity and AOD behavior remain unverified in this collection. No device authentication or firmware changes are included.

## Türkçe

Bu depo, Huawei Theme Studio 11.0.20.310 (HWHD09) için V1–V5 yerel yamalarını içerir. V1–V4 için kullanıcı tarafından editör üzerinde doğrulanan sonuçlar yukarıdaki tabloda belirtilmiştir. V5 deneysel profil genişletmesidir; tüm Complication kontrollerini açmaz ve doğrudan saate gönderme özelliği eklemez.

Python 3.9+ kurulu olmalı. Theme Studio'yu tamamen kapatıp kurulum klasörünü ilgili BAT dosyasına sürükleyin. V1'den V5'e sırasıyla ilerleyin. Geri almak için V5'ten V1'e ters sırayla Restore betiklerini kullanın. Yedekleri silmeyin. Hash hatalarında zorla kurulum yapmayın.

Her yamanın kendi README ve test raporu korunmuştur. `SHA256SUMS.txt` paketteki orijinal yama dosyalarının SHA-256 özetlerini içerir. Orijinal Huawei uygulaması, HWT görselleri ve firmware dağıtılmaz.

## Related project

The HWT import converter is maintained separately: [Huawei-hwt-Watchface-Extractor-Repack-Tools](https://github.com/emrahb-ai/Huawei-hwt-Watchface-Extractor-Repack-Tools).

## License

No project-wide license has been selected yet. Huawei trademarks and original application code remain subject to their respective rights. Review applicable terms before using or redistributing patches.

> Initial repository setup: patch source upload is pending.

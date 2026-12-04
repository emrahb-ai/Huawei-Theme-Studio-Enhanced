Theme Studio 11.0.20.310 - Sleep Profile Patch (experimental)

1. Close Theme Studio completely.
2. Extract this ZIP. Keep the PY and BAT files in the same folder.
3. Drag the installed Theme Studio folder OR the exact smart-watch-spec-1.0.json
   file onto Sleep_Enable.bat. Alternatively double-click the BAT and select JSON.
   The file is under resources/resources/watchface-template relative to install root.
4. Restart Theme Studio. Import the pre-export V11 or V12 OffsetOnly HWT again.
   Select Custom Container -> Option 6; check Combined Res and Arc Res Value Type.
5. To isolate the manufacturer-defined ratio, use Sleep_Ratio_Only.bat instead.
6. To revert, drag the same installed folder or JSON onto Sleep_Restore.bat.
   Backup remains beside the original JSON.
Python 3.9+; no external modules. If installed in a protected directory,
Windows may require an administrator terminal. No ASAR or executable modified.
Only the exact original profile SHA-256 from your uploaded installation is accepted.

143 Sleep Ratio: copied from the supplied Fara profile.
357 Sleep Duration: experimental Raw UI declaration with a sample integer 7.
Not an official definition; no proven fractional or unit rendering. The Galileo
Combined Res mapping lacks float_data, res_decimal_point, unit_icon and
res_unit_icon; the patch does not implement these. Do not assume exported HWT
preserves them. Actual editor/preview/export and device tests are pending.
No firmware, signature, or installation checks are changed.

Theme Studio Combined Res Alignment Patch V4
Requires exact Sleep Preview Patch V3 and V2 profile/mapping. No HWT changes.
1. Close Theme Studio including background processes.
2. Drag the Theme Studio installation folder onto CombinedRes_Alignment_Check.bat.
3. If compatible, drag it onto CombinedRes_Alignment_Enable.bat.
4. Restart, reimport the same HWT, toggle widget visibility, change values, and check Preview.
5. Restore with CombinedRes_Alignment_Restore.bat to recover exact V3.
The patch replaces the imperative alignment for Combined Res layers with a resPosition
with a declarative percentage translation, preserves the magnetic rotation exception,
and reads actual pixel offsets for alignment guides via computed CSS matrices.
Other layer types and Combined Res without resPosition retain their prior rendering behavior.
No firmware, HWT, XML positions, profile, or mapping is modified.
Backup: app.asar.combined-align-v4.bak. Do not delete.
Tested syntax, ASAR round-trip, apply/check/reapply/restore, and browser fixture with the
actual patched style function: 18 cases, three hide/show cycles per case, three widths,
three alignments and two playing states. Not tested in actual Theme Studio GUI or on watch.
If WinError 5: close the editor completely and run from an elevated CMD if needed.

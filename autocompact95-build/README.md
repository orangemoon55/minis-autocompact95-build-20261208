# AutoCompact95 — independent native build

This is an **unofficial modified OpenMinis build**, not an upstream release and not a dynamically installable Minis plugin.

- Upstream: https://github.com/OpenMinis/OpenMinis
- Fixed upstream commit: `1a71df0f381cefde80bf912b723de6f9831bc177`
- Existing native source change: `nativeAutoCompact95RecordDispatch()` records a logical non-preset model dispatch; `nativeAutoCompact95AtBoundary()` gates the next dispatch at 95 rounds and commits same-session native compaction at a safe tool boundary. Internal transport retries, summary calls and title calls are excluded.
- Only two upstream Swift files are changed. The patch is `HOST.patch`; `SOURCE_PROVENANCE.json` identifies both original and modified blobs.
- The complete upstream GPL-3.0 license, third-party notices, attribution, source and submodule references are retained. This modified build is distributed under the same applicable license terms. Dependency-specific terms still apply.
- `workflow_dispatch` is the only build trigger. Publishing this repository does not itself start CI. A device Release build is used; simulator/native runtime tests are **not** claimed.
- The workflow builds iSH, LAME/FFmpeg and Rclone/Tailscale with upstream source scripts, uses an empty example ProviderCustomization configuration, and includes no provider tokens, developer signing identities, real conversations, or private device data. SwiftPM's upstream VAD dependency is a declared prebuilt binary target; SwiftPM validates its manifest checksum. The first resolution is saved as Package.resolved, not claimed to reproduce across arbitrary future dates.

## Artifact

A successful job produces `Minis-AutoCompact95-unsigned.ipa`, `IPA_VERIFICATION.json`, source/toolchain metadata, command logs and an Xcode result bundle. All embedded Mach-O images are checked after removing signatures; the IPA is for user-controlled signing, **not immediately installable**.

The bundle ID remains upstream's `com.openminis.app`. Do not install over an existing app without an independent backup/export. Signing, provisioning, app groups, iCloud/entitlement compatibility, installation, app launch and actual 95-round runtime compaction require separate verification. This build does not change the currently installed Minis app or its configuration.

## Limits

The existing source verification and copy rollback/reapply were completed before this build. They are not Swift typechecking or on-device evidence. A successful Xcode build will prove compilation/linking for this exact source only. First migration can initialize the round counter from retained assistant history; it cannot reconstruct earlier failed dispatches that were never journaled.

To reproduce, check out this repository with its pinned submodules and run `.github/workflows/autocompact95.yml` on a macOS runner with an iOS 26.2+ Xcode SDK. Follow the upstream `BUILDING.md` for dependency details.

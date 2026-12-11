# Schedule Widget — Android source project

This is a clean Android Studio reconstruction inspired by the uploaded `WebWidget.apk`.
It is a new implementation, not the original app's recovered source.

## Included in this first build
- Native Android app with a live widget preview.
- Preset palettes (Ocean, Midnight, Lavender, Mint).
- Editable background/accent/text colors using hex values.
- Adjustable background opacity and corner radius in the editor preview.
- Editable widget headline and subtitle.
- Android home-screen widget; saving settings refreshes all placed instances.

## Build
Open the `android-app` folder in Android Studio (Giraffe or newer), let Gradle sync,
then choose **Build → Build APK(s)**. The debug APK is written to
`app/build/outputs/apk/debug/app-debug.apk`.

## Notes
The current source is a functional foundation. Android launchers have different limits
for widget background rendering; opacity and custom corner radius are previewed in the
editor, while the widget uses RemoteViews-compatible rendering. More advanced schedule
editing, HTML import/editor and per-widget independent profiles can be added in later iterations.

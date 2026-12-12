from pathlib import Path

source = Path("android-source/app/src/main/java/com/fosnap/webwidgets/ui/ScheduleEditorActivity.kt")
text = source.read_text(encoding="utf-8")
broken = 'sb.append("' + "\n" + '")'
fixed = 'sb.append("\\n")'

if broken in text:
    text = text.replace(broken, fixed)
    source.write_text(text, encoding="utf-8")
    print("Fixed broken newline literal in ScheduleEditorActivity.kt")
elif fixed in text:
    print("Kotlin newline literal is already fixed")
else:
    raise SystemExit("Expected broken/fixed sb.append newline expression was not found")

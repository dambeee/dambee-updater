from pathlib import Path

path = Path("android-project/app/src/main/java/com/fosnap/webwidgets/ui/ScheduleEditorActivity.kt")
source = path.read_text(encoding="utf-8")
broken = 'sb.append("' + "\n" + '")'
fixed = 'sb.append("\\n")'

if broken in source:
    source = source.replace(broken, fixed, 1)
elif fixed not in source:
    raise SystemExit("Expected broken newline literal was not found; refusing an unsafe patch")

path.write_text(source, encoding="utf-8")
print("Applied ScheduleEditorActivity newline-literal fix")

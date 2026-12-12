from pathlib import Path

ROOT = Path("android-source")

def replace_once(path, old, new):
    file = ROOT / path
    text = file.read_text(encoding="utf-8")
    if new in text:
        return
    if old not in text:
        raise SystemExit(f"Expected source block not found: {path}")
    file.write_text(text.replace(old, new, 1), encoding="utf-8")

replace_once(
    "app/src/main/java/com/fosnap/webwidgets/engine/HtmlWidgetRenderer.kt",
    """        val heightDp = when {
            maxH > 0 -> maxH
            minH > 0 -> minH
            else -> max(fallbackH, 64)
        }
""",
    """        // Use matching MIN dimensions. Mixing MIN_WIDTH with MAX_HEIGHT
        // changes the aspect ratio and stretches/crops the rendered widget.
        val heightDp = when {
            minH > 0 -> minH
            maxH > 0 -> maxH
            else -> max(fallbackH, 64)
        }
"""
)

old_css = """@media(max-height:360px){.summary{padding:6px 8px}.hero{padding:2px 0}.schedule{padding:5px 6px}.schedule-head{margin-bottom:2px}.schedule-title{font-size:7px;letter-spacing:.6px}.count{font-size:7px;padding:2px 5px}.lesson{grid-template-columns:34px minmax(0,1fr);gap:3px;padding:1px 0}.lesson-time{font-size:7.5px;line-height:1.05}.lesson-name{font-size:8.5px;line-height:1.02}.lesson-room{font-size:7px;padding:1px 4px}.lesson-info{gap:2px}.subline{font-size:8px}.time-pill{margin-top:3px;padding:2px 5px;font-size:7.5px}.eyebrow{font-size:7px}.status{font-size:8px}h1{font-size:15px}.ring{width:28px;height:28px}.bottom-copy strong{font-size:8px}.bottom-copy span{font-size:7px}}
"""
new_css = """/* Compact landscape widgets (including 4x2): full-width lesson list.
   A launcher widget is rendered to a bitmap, so an inner scrolling list is
   not actually scrollable. Fit every lesson into the available image. */
@media(max-height:360px){
 .card{grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(0,1fr)}
 .summary{display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-rows:auto auto;gap:2px 6px;padding:4px 8px;border-right:0;border-bottom:1px solid var(--line)}
 .eyebrow{grid-column:1/-1;font-size:7px;letter-spacing:.5px}
 .hero{grid-column:1;grid-row:2;display:flex;flex-direction:row;align-items:center;gap:5px;padding:0;min-width:0}
 .status{font-size:7px;letter-spacing:.3px;white-space:nowrap}
 h1{font-size:10px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0}
 .subline{display:none}
 .time-pill{margin:0;padding:2px 5px;font-size:7px;white-space:nowrap}
 .bottom{grid-column:2;grid-row:2;gap:4px}
 .ring{width:23px;height:23px}
 .bottom-copy{display:none}
 .schedule{padding:4px 8px;overflow:hidden}
 .schedule-head{margin-bottom:2px;gap:4px}
 .schedule-title{font-size:7px;letter-spacing:.4px}
 .count{font-size:7px;padding:1px 4px}
 .lesson-list{overflow:hidden;padding-right:0}
 .lesson{grid-template-columns:35px minmax(0,1fr);gap:4px;padding:1px 0;min-height:0}
 .lesson-time{font-size:7.5px;line-height:1.05}
 .lesson-info{gap:4px;flex-wrap:nowrap;overflow:hidden}
 .lesson-name{font-size:8px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
 .lesson-room{font-size:7px;padding:1px 4px;flex:none}
 .empty{padding:3px 4px;font-size:8px;line-height:1.2}
 .foot{display:none}
}
"""
replace_once("app/src/main/assets/presets/schedule_9zh.html", old_css, new_css)

replace_once(
    "app/src/main/java/com/fosnap/webwidgets/engine/HtmlWidgetRenderer.kt",
    """                useWideViewPort = true
                loadWithOverviewMode = true
""",
    """                // Respect the HTML viewport meta tag. Overview mode creates a
                // virtual 980px viewport and breaks the widget's responsive breakpoints.
                useWideViewPort = false
                loadWithOverviewMode = false
"""
)

replace_once(
    "app/src/main/assets/presets/schedule_9zh.html",
    """ .hero{grid-column:1;grid-row:2;display:flex;flex-direction:row;align-items:center;gap:5px;padding:0;min-width:0}
 .status{font-size:7px;letter-spacing:.3px;white-space:nowrap}
 h1{font-size:10px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0}
 .subline{display:none}
 .time-pill{margin:0;padding:2px 5px;font-size:7px;white-space:nowrap}
""",
    """ .hero{grid-column:1;grid-row:2;display:flex;flex-direction:row;align-items:center;gap:5px;padding:0;min-width:0}
 .hero>*{min-width:0}
 .status{font-size:7px;letter-spacing:.3px;white-space:nowrap;flex:none}
 h1{font-size:10px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;margin:0;min-width:0;flex:1 1 auto}
 .subline{display:none}
 .time-pill{margin:0;padding:2px 5px;font-size:7px;white-space:nowrap;flex:none}
"""
)
replace_once(
    "app/src/main/assets/presets/schedule_9zh.html",
    """ .lesson-name{font-size:8px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
""",
    """ .lesson-name{font-size:8px;line-height:1.05;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;min-width:0;flex:1 1 auto}
"""
)

replace_once(
    "app/src/main/res/layout/activity_main.xml",
    """                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_marginEnd="6dp"
                android:layout_weight="1"
                android:text="+ Виджет"
                android:textSize="12sp" />""",
    """                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_marginEnd="4dp"
                android:layout_weight="1"
                android:minWidth="0dp"
                android:text="+ Виджет"
                android:textSize="10sp" />"""
)
replace_once(
    "app/src/main/res/layout/activity_main.xml",
    """                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginEnd="6dp"
                android:text="Батарея"
                android:textColor="@color/accent_ice"
                android:textSize="11.5sp" """.rstrip(),
    """                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_marginEnd="4dp"
                android:layout_weight="1"
                android:minWidth="0dp"
                android:text="Батарея"
                android:textColor="@color/accent_ice"
                android:textSize="10sp" """
)
replace_once(
    "app/src/main/res/layout/activity_main.xml",
    """                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="Будильники"
                android:textColor="@color/text_primary"
                android:textSize="11.5sp" """.rstrip(),
    """                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:minWidth="0dp"
                android:text="Будильники"
                android:textColor="@color/text_primary"
                android:textSize="10sp" """
)

replace_once(
    "app/src/main/res/layout/item_widget_card.xml",
    """            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginEnd="6dp"
            android:text="Обновить"
            android:textColor="@color/accent_ice"
            android:textSize="12sp" """.rstrip(),
    """            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_marginEnd="4dp"
            android:layout_weight="1"
            android:minWidth="0dp"
            android:text="Обновить"
            android:textColor="@color/accent_ice"
            android:textSize="10sp" """
)
replace_once(
    "app/src/main/res/layout/item_widget_card.xml",
    """            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="Просмотр"
            android:textColor="@color/text_primary"
            android:textSize="12sp" """.rstrip(),
    """            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:minWidth="0dp"
            android:text="Просмотр"
            android:textColor="@color/text_primary"
            android:textSize="10sp" """
)

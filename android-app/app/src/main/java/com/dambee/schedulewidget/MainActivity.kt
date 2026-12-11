package com.dambee.schedulewidget

import android.app.Activity
import android.graphics.Color
import android.graphics.Typeface
import android.graphics.drawable.GradientDrawable
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.*

class MainActivity : Activity() {
    private lateinit var preview: LinearLayout
    private lateinit var previewTitle: TextView
    private lateinit var previewSubtitle: TextView
    private lateinit var previewLabel: TextView
    private lateinit var backgroundInput: EditText
    private lateinit var accentInput: EditText
    private lateinit var textInput: EditText
    private lateinit var mutedInput: EditText
    private lateinit var alpha: SeekBar
    private lateinit var radius: SeekBar
    private lateinit var headline: EditText
    private lateinit var subtitle: EditText
    private var bg = Color.rgb(11, 23, 41)
    private var accent = Color.rgb(54, 189, 245)
    private var text = Color.rgb(244, 248, 255)
    private var muted = Color.rgb(168, 188, 212)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        loadPrefs()
        buildScreen()
        renderPreview()
    }

    private fun loadPrefs() {
        val p = WidgetPrefs.prefs(this)
        bg = p.getInt("background_color", bg)
        accent = p.getInt("accent_color", accent)
        text = p.getInt("text_color", text)
        muted = p.getInt("muted_color", muted)
    }

    private fun buildScreen() {
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(20), dp(24), dp(20), dp(24))
            setBackgroundColor(Color.rgb(8, 15, 29))
        }
        val scroll = ScrollView(this).apply { addView(root) }
        setContentView(scroll)

        root.addView(label("SCHEDULE STUDIO  /  9Ж", 11, Color.rgb(117, 207, 255), true))
        root.addView(label("Настройка виджета", 27, Color.WHITE, true).apply {
            setPadding(0, dp(8), 0, dp(6))
        })
        root.addView(label("Меняй оформление — результат сразу виден ниже.", 14, 0xFFA8BCD4.toInt(), false))

        preview = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(18), dp(17), dp(18), dp(17))
            val lp = LinearLayout.LayoutParams(-1, dp(158))
            lp.setMargins(0, dp(22), 0, dp(22))
            layoutParams = lp
        }
        previewLabel = label("РАСПИСАНИЕ · 9Ж", 10, accent, true)
        previewTitle = label("Пары окончены", 22, text, true).apply { setPadding(0, dp(10), 0, dp(4)) }
        previewSubtitle = label("Завтра: расписание на учебный день", 13, muted, false)
        preview.addView(previewLabel); preview.addView(previewTitle); preview.addView(previewSubtitle)
        root.addView(preview)

        root.addView(section("Содержание"))
        headline = edit("Заголовок", WidgetPrefs.text(this, "headline", "Пары окончены"))
        subtitle = edit("Подзаголовок", WidgetPrefs.text(this, "subtitle", "Завтра: расписание на учебный день"))

        root.addView(section("Палитра"))
        backgroundInput = colorField("Фон", bg)
        accentInput = colorField("Акцент", accent)
        textInput = colorField("Основной текст", text)
        mutedInput = colorField("Вторичный текст", muted)

        root.addView(section("Вид"))
        root.addView(label("Прозрачность фона", 13, 0xFFA8BCD4.toInt(), false))
        alpha = SeekBar(this).apply { max = 80; progress = WidgetPrefs.alpha(this@MainActivity) - 20 }
        root.addView(alpha)
        root.addView(label("Скругление углов", 13, 0xFFA8BCD4.toInt(), false).apply { setPadding(0, dp(10), 0, 0) })
        radius = SeekBar(this).apply { max = 32; progress = WidgetPrefs.radius(this@MainActivity) - 8 }
        root.addView(radius)

        val presets = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                listOf("Своя тема", "Ocean", "Midnight", "Lavender", "Mint"))
        }
        root.addView(section("Готовые темы"))
        root.addView(presets)
        presets.onItemSelectedListener = object : android.widget.AdapterView.OnItemSelectedListener {
            override fun onNothingSelected(parent: android.widget.AdapterView<*>?) {}
            override fun onItemSelected(parent: android.widget.AdapterView<*>?, view: View?, position: Int, id: Long) {
                when(position) {
                    1 -> applyPreset(0xFF0B1B30.toInt(), 0xFF38C5FF.toInt(), 0xFFF4FAFF.toInt(), 0xFFA9C5DF.toInt())
                    2 -> applyPreset(0xFF080D18.toInt(), 0xFF8DAEFF.toInt(), 0xFFF5F6FF.toInt(), 0xFF9BA8C1.toInt())
                    3 -> applyPreset(0xFF171329.toInt(), 0xFFB7A1FF.toInt(), 0xFFF8F4FF.toInt(), 0xFFB9AECF.toInt())
                    4 -> applyPreset(0xFF0B211F.toInt(), 0xFF70E5C4.toInt(), 0xFFF0FFFA.toInt(), 0xFFA8CFC2.toInt())
                }
            }
        }

        val save = Button(this).apply { text = "Сохранить и обновить виджет" }
        root.addView(save, LinearLayout.LayoutParams(-1, dp(52)).apply { topMargin = dp(24) })
        save.setOnClickListener { saveSettings() }
        listOf(backgroundInput, accentInput, textInput, mutedInput).forEach { field ->
            field.setOnFocusChangeListener { _, hasFocus -> if (!hasFocus) renderPreview() }
        }
        listOf(headline, subtitle).forEach { it.setOnFocusChangeListener { _, hasFocus -> if (!hasFocus) renderPreview() } }
        alpha.setOnSeekBarChangeListener(simpleSeek { renderPreview() })
        radius.setOnSeekBarChangeListener(simpleSeek { renderPreview() })
    }

    private fun applyPreset(b: Int, a: Int, t: Int, m: Int) {
        bg=b; accent=a; text=t; muted=m
        backgroundInput.setText(hex(b)); accentInput.setText(hex(a))
        textInput.setText(hex(t)); mutedInput.setText(hex(m))
        renderPreview()
    }

    private fun saveSettings() {
        val parsedBg = parseColor(backgroundInput.text.toString()) ?: bg
        val parsedAccent = parseColor(accentInput.text.toString()) ?: accent
        val parsedText = parseColor(textInput.text.toString()) ?: text
        val parsedMuted = parseColor(mutedInput.text.toString()) ?: muted
        bg=parsedBg; accent=parsedAccent; text=parsedText; muted=parsedMuted
        WidgetPrefs.prefs(this).edit()
            .putInt("background_color", bg).putInt("accent_color", accent)
            .putInt("text_color", text).putInt("muted_color", muted)
            .putInt("background_alpha", alpha.progress + 20)
            .putInt("corner_radius", radius.progress + 8)
            .putString("headline", headline.text.toString().ifBlank { "Пары окончены" })
            .putString("subtitle", subtitle.text.toString().ifBlank { "Завтра: расписание на учебный день" })
            .apply()
        ScheduleWidgetProvider.refresh(this)
        Toast.makeText(this, "Настройки сохранены. Виджеты обновлены.", Toast.LENGTH_SHORT).show()
        renderPreview()
    }

    private fun renderPreview() {
        if (!::preview.isInitialized) return
        val b = parseColor(if (::backgroundInput.isInitialized) backgroundInput.text.toString() else hex(bg)) ?: bg
        val a = parseColor(if (::accentInput.isInitialized) accentInput.text.toString() else hex(accent)) ?: accent
        val t = parseColor(if (::textInput.isInitialized) textInput.text.toString() else hex(text)) ?: text
        val m = parseColor(if (::mutedInput.isInitialized) mutedInput.text.toString() else hex(muted)) ?: muted
        val alphaValue = if (::alpha.isInitialized) alpha.progress + 20 else 90
        val radiusValue = if (::radius.isInitialized) radius.progress + 8 else 24
        preview.background = GradientDrawable().apply {
            cornerRadius = dp(radiusValue).toFloat()
            setColor(Color.argb(alphaValue * 255 / 100, Color.red(b), Color.green(b), Color.blue(b)))
            setStroke(dp(1), Color.argb(90, Color.red(a), Color.green(a), Color.blue(a)))
        }
        previewLabel.setTextColor(a); previewTitle.setTextColor(t); previewSubtitle.setTextColor(m)
        previewTitle.text = if (::headline.isInitialized) headline.text.toString().ifBlank { "Пары окончены" } else "Пары окончены"
        previewSubtitle.text = if (::subtitle.isInitialized) subtitle.text.toString().ifBlank { "Завтра: расписание на учебный день" } else "Завтра: расписание на учебный день"
    }

    private fun colorField(caption: String, value: Int): EditText {
        val wrap = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        wrap.addView(label(caption, 13, 0xFFA8BCD4.toInt(), false))
        val field = EditText(this).apply {
            setSingleLine(true); setText(hex(value)); setTextColor(Color.WHITE)
            setHint("#RRGGBB"); textSize = 14f
            setPadding(dp(12), dp(8), dp(12), dp(8))
            setBackgroundColor(0xFF17253A.toInt())
        }
        wrap.addView(field)
        (contentViewRoot() as? LinearLayout)?.addView(wrap)
        return field
    }

    private fun contentViewRoot(): View? = (findViewById<View>(android.R.id.content) as? android.widget.FrameLayout)?.getChildAt(0)?.let {
        (it as? ScrollView)?.getChildAt(0)
    }

    private fun edit(hintText: String, value: String): EditText {
        val group = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL }
        group.addView(label(hintText, 13, 0xFFA8BCD4.toInt(), false))
        val e = EditText(this).apply {
            setSingleLine(true); setText(value); setTextColor(Color.WHITE); textSize = 15f
            setPadding(dp(12), dp(8), dp(12), dp(8)); setBackgroundColor(0xFF17253A.toInt())
        }
        group.addView(e); (findViewById<View>(android.R.id.content) as? android.widget.FrameLayout)?.let {
            ((it.getChildAt(0) as? ScrollView)?.getChildAt(0) as? LinearLayout)?.addView(group)
        }
        return e
    }

    private fun section(s: String) = label(s.uppercase(), 11, 0xFF75CFFF.toInt(), true).apply {
        setPadding(0, dp(18), 0, dp(8))
    }
    private fun label(s: String, size: Int, color: Int, bold: Boolean) = TextView(this).apply {
        text=s; textSize=size.toFloat(); setTextColor(color)
        if (bold) typeface=Typeface.DEFAULT_BOLD
    }
    private fun simpleSeek(onChange: () -> Unit) = object : SeekBar.OnSeekBarChangeListener {
        override fun onProgressChanged(seekBar: SeekBar?, progress: Int, fromUser: Boolean) { onChange() }
        override fun onStartTrackingTouch(seekBar: SeekBar?) {}
        override fun onStopTrackingTouch(seekBar: SeekBar?) {}
    }
    private fun parseColor(s: String): Int? = try { Color.parseColor(if (s.startsWith("#")) s else "#$s") } catch (_: Exception) { null }
    private fun hex(c: Int) = String.format("#%06X", 0xFFFFFF and c)
    private fun dp(v: Int) = (v * resources.displayMetrics.density).toInt()
}

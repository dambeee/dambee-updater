package com.dambee.schedulewidget

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.drawable.GradientDrawable
import android.widget.RemoteViews

object WidgetPrefs {
    private const val FILE = "schedule_widget_settings"
    fun prefs(context: Context) = context.getSharedPreferences(FILE, Context.MODE_PRIVATE)
    fun color(context: Context, key: String, fallback: Int) = prefs(context).getInt(key, fallback)
    fun text(context: Context, key: String, fallback: String) =
        prefs(context).getString(key, fallback) ?: fallback
    fun alpha(context: Context) = prefs(context).getInt("background_alpha", 90).coerceIn(20, 100)
    fun radius(context: Context) = prefs(context).getInt("corner_radius", 24).coerceIn(8, 40)
}

class ScheduleWidgetProvider : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) {
        ids.forEach { updateOne(context, manager, it) }
    }

    companion object {
        fun refresh(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val ids = manager.getAppWidgetIds(ComponentName(context, ScheduleWidgetProvider::class.java))
            ids.forEach { updateOne(context, manager, it) }
        }

        private fun backgroundBitmap(context: Context): Bitmap {
            val width = 720
            val height = 360
            val density = context.resources.displayMetrics.density
            val base = WidgetPrefs.color(context, "background_color", Color.rgb(11, 23, 41))
            val accent = WidgetPrefs.color(context, "accent_color", Color.rgb(54, 189, 245))
            val alpha = WidgetPrefs.alpha(context) * 255 / 100
            val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
            val canvas = Canvas(bitmap)
            val shape = GradientDrawable().apply {
                shape = GradientDrawable.RECTANGLE
                cornerRadius = WidgetPrefs.radius(context) * density
                setColor(Color.argb(alpha, Color.red(base), Color.green(base), Color.blue(base)))
                setStroke((density * 1.2f).toInt().coerceAtLeast(1),
                    Color.argb(105, Color.red(accent), Color.green(accent), Color.blue(accent)))
            }
            shape.setBounds(1, 1, width - 1, height - 1)
            shape.draw(canvas)
            return bitmap
        }

        private fun updateOne(context: Context, manager: AppWidgetManager, id: Int) {
            val views = RemoteViews(context.packageName, R.layout.widget_schedule)
            val accent = WidgetPrefs.color(context, "accent_color", Color.rgb(54, 189, 245))
            val titleColor = WidgetPrefs.color(context, "text_color", Color.rgb(244, 248, 255))
            val subtitleColor = WidgetPrefs.color(context, "muted_color", Color.rgb(168, 188, 212))
            views.setImageViewBitmap(R.id.widget_background, backgroundBitmap(context))
            views.setTextColor(R.id.widget_label, accent)
            views.setTextColor(R.id.widget_title, titleColor)
            views.setTextColor(R.id.widget_subtitle, subtitleColor)
            views.setTextColor(R.id.widget_footer, accent)
            views.setTextViewText(R.id.widget_label, WidgetPrefs.text(context, "eyebrow", "РАСПИСАНИЕ · 9Ж"))
            views.setTextViewText(R.id.widget_title, WidgetPrefs.text(context, "headline", "Пары окончены"))
            views.setTextViewText(R.id.widget_subtitle, WidgetPrefs.text(context, "subtitle", "Завтра: расписание на учебный день"))
            views.setTextViewText(R.id.widget_footer, "Настроить  →")
            val intent = PendingIntent.getActivity(
                context, 0, Intent(context, MainActivity::class.java),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            views.setOnClickPendingIntent(R.id.widget_root, intent)
            manager.updateAppWidget(id, views)
        }
    }
}

package com.muffiinmoose.recomp;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.os.Bundle;
import android.os.SystemClock;
import android.widget.RemoteViews;
import org.json.JSONObject;
import java.text.DateFormat;
import java.util.Date;

/** Fasting timer, counting up live. Compact (1x1): label, timer and a thin progress bar; tap to open. */
public class FastWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, views(c, m, id));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle o) {
        m.updateAppWidget(id, views(c, m, id));
    }

    static RemoteViews views(Context c, AppWidgetManager m, int id) {
        return WidgetData.views(c, m, id, FastWidget::build, 150f, 100f);
    }

    private static String stage(double h) {
        if (h >= 24) return "Deep fast";
        if (h >= 18) return "Ketosis building";
        if (h >= 12) return "Fat burning";
        if (h >= 4) return "Settling";
        return "Digesting";
    }

    static RemoteViews build(Context c, boolean small) {
        RemoteViews v = new RemoteViews(c.getPackageName(), small ? R.layout.widget_fast_s : R.layout.widget_fast);
        JSONObject d = WidgetData.read(c);
        if (small) WidgetData.paint(v, d, R.id.f_root, new int[]{R.id.f_time}, new int[]{R.id.f_lbl}, 0, R.id.f_prog);
        else WidgetData.paint(v, d, R.id.f_root, new int[]{R.id.f_time}, new int[]{R.id.f_lbl, R.id.f_sub}, R.id.f_btn, R.id.f_prog);
        JSONObject f = d == null ? null : d.optJSONObject("fast");
        long now = System.currentTimeMillis();
        if (f != null && f.optBoolean("active")) {
            long start = f.optLong("start");
            int goal = Math.max(1, f.optInt("goal", 16));
            long el = Math.max(0, now - start);
            double h = el / 3600000.0;
            v.setChronometer(R.id.f_time, SystemClock.elapsedRealtime() - el, null, true);
            v.setProgressBar(R.id.f_prog, 100, (int) Math.min(100, h / goal * 100), false);
            if (small) v.setTextViewText(R.id.f_lbl, h >= goal ? "Goal ✓" : "Fast · " + (goal == 23 ? "OMAD" : goal + "h"));
            else {
                String end = DateFormat.getTimeInstance(DateFormat.SHORT).format(new Date(start + goal * 3600000L));
                v.setTextViewText(R.id.f_lbl, "Fasting · " + (goal == 23 ? "OMAD" : goal + " h"));
                v.setTextViewText(R.id.f_sub, h >= goal ? "Goal reached · " + stage(h) : stage(h) + " · goal at " + end);
                v.setTextViewText(R.id.f_btn, "End");
                v.setOnClickPendingIntent(R.id.f_btn, WidgetData.open(c, "fastend", 22));
            }
        } else {
            long last = f == null ? 0 : f.optLong("lastEnd");
            int goal = f == null ? 16 : f.optInt("goal", 16);
            if (last > 0) v.setChronometer(R.id.f_time, SystemClock.elapsedRealtime() - Math.max(0, now - last), null, true);
            else v.setChronometer(R.id.f_time, SystemClock.elapsedRealtime(), null, false);
            v.setProgressBar(R.id.f_prog, 100, 0, false);
            if (small) v.setTextViewText(R.id.f_lbl, "Eating");
            else {
                v.setTextViewText(R.id.f_lbl, "Eating window");
                v.setTextViewText(R.id.f_sub, last > 0 ? "since your last fast. Tap Start when you finish eating." : "Tap Start when you finish eating.");
                v.setTextViewText(R.id.f_btn, "Start " + (goal == 23 ? "OMAD" : goal + " h"));
                v.setOnClickPendingIntent(R.id.f_btn, WidgetData.open(c, "faststart", 21));
            }
        }
        v.setOnClickPendingIntent(R.id.f_root, WidgetData.open(c, "fast", 20));
        return v;
    }
}

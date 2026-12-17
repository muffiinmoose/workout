package com.muffiinmoose.recomp;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.widget.RemoteViews;
import org.json.JSONObject;

/** Streaks: weeks of lifting in a row, protein days and fasting goals. */
public class StreakWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, build(c));
    }

    static RemoteViews build(Context c) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_streak);
        JSONObject d = WidgetData.read(c);
        v.setInt(R.id.s_root, "setBackgroundResource", WidgetData.background(d));
        JSONObject s = d == null ? null : d.optJSONObject("streak");
        if (s != null) {
            int lw = s.optInt("lw");
            v.setTextViewText(R.id.s_big, String.valueOf(lw));
            v.setTextViewText(R.id.s_bigl, lw == 1 ? "week lifting\nstreak" : "weeks lifting\nstreak");
            int pd = s.optInt("pd"), fg = s.optInt("fg"), prs = s.optInt("prs");
            v.setTextViewText(R.id.s_a, pd + (pd == 1 ? " day" : " days") + "\nof protein");
            v.setTextViewText(R.id.s_b, s.optBoolean("fasting") ? fg + (fg == 1 ? " fast" : " fasts") + "\nhit in a row" : prs + (prs == 1 ? " record" : " records") + "\nthis month");
        } else {
            v.setTextViewText(R.id.s_a, "Open Recomp");
            v.setTextViewText(R.id.s_b, "");
        }
        v.setOnClickPendingIntent(R.id.s_root, WidgetData.open(c, "today", 11));
        return v;
    }
}

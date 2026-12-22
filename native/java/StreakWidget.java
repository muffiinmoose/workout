package com.muffiinmoose.recomp;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.os.Bundle;
import android.widget.RemoteViews;
import org.json.JSONObject;

/** Streaks. Compact (1x1): just the lifting streak. */
public class StreakWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, views(c, m, id));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle o) {
        m.updateAppWidget(id, views(c, m, id));
    }

    static RemoteViews views(Context c, AppWidgetManager m, int id) {
        return WidgetData.views(c, m, id, StreakWidget::build, 110f, 100f);
    }

    static RemoteViews build(Context c, boolean small) {
        RemoteViews v = new RemoteViews(c.getPackageName(), small ? R.layout.widget_streak_s : R.layout.widget_streak);
        JSONObject d = WidgetData.read(c);
        if (small) WidgetData.paint(v, d, R.id.s_root, new int[]{R.id.s_big}, new int[]{R.id.s_bigl}, 0);
        else WidgetData.paint(v, d, R.id.s_root, new int[]{R.id.s_big, R.id.s_a, R.id.s_b}, new int[]{R.id.s_hd, R.id.s_bigl}, 0);
        JSONObject s = d == null ? null : d.optJSONObject("streak");
        int lw = s == null ? 0 : s.optInt("lw");
        v.setTextViewText(R.id.s_big, String.valueOf(lw));
        if (small) v.setTextViewText(R.id.s_bigl, lw == 1 ? "wk streak" : "wk streak");
        else {
            v.setTextViewText(R.id.s_bigl, lw == 1 ? "week lifting\nstreak" : "weeks lifting\nstreak");
            if (s != null) {
                int pd = s.optInt("pd"), fg = s.optInt("fg"), prs = s.optInt("prs");
                v.setTextViewText(R.id.s_a, pd + (pd == 1 ? " day" : " days") + "\nof protein");
                v.setTextViewText(R.id.s_b, s.optBoolean("fasting") ? fg + (fg == 1 ? " fast" : " fasts") + "\nhit in a row" : prs + (prs == 1 ? " record" : " records") + "\nthis month");
            } else {
                v.setTextViewText(R.id.s_a, "Open Recomp");
                v.setTextViewText(R.id.s_b, "");
            }
        }
        v.setOnClickPendingIntent(R.id.s_root, WidgetData.open(c, "today", 11));
        return v;
    }
}

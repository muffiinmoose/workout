package com.muffiinmoose.recomp;

import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.Context;
import android.os.Bundle;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Today: the plan and the week's progress. Compact (2x1): workout name and one line of progress. */
public class RecompWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, views(c, m, id));
    }

    @Override
    public void onAppWidgetOptionsChanged(Context c, AppWidgetManager m, int id, Bundle o) {
        m.updateAppWidget(id, views(c, m, id));
    }

    static void refresh(Context c) { WidgetData.refreshAll(c); }

    static RemoteViews views(Context c, AppWidgetManager m, int id) {
        return WidgetData.views(c, m, id, RecompWidget::build, 180f, 100f);
    }

    static RemoteViews build(Context c, boolean small) {
        RemoteViews v = new RemoteViews(c.getPackageName(), small ? R.layout.widget_recomp_s : R.layout.widget_recomp);
        JSONObject d = WidgetData.read(c);
        boolean canStart = false;
        if (small) WidgetData.paint(v, d, R.id.w_root, new int[]{R.id.w_title}, new int[]{R.id.w_sub}, 0);
        else WidgetData.paint(v, d, R.id.w_root, new int[]{R.id.w_title, R.id.w_v1, R.id.w_v2, R.id.w_v3}, new int[]{R.id.w_week, R.id.w_sub, R.id.w_l1, R.id.w_l2, R.id.w_l3}, R.id.w_btn, R.id.w_p1, R.id.w_p2, R.id.w_p3);
        try {
            if (d != null) {
                String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
                boolean fresh = today.equals(d.optString("date"));
                JSONArray st = fresh ? d.optJSONArray("stats") : null;
                v.setTextViewText(R.id.w_title, fresh ? d.optString("title", "Recomp") : "New day");
                if (small) {
                    StringBuilder line = new StringBuilder();
                    if (st != null) for (int i = 0; i < Math.min(2, st.length()); i++) {
                        JSONObject o = st.getJSONObject(i);
                        if (line.length() > 0) line.append(" · ");
                        line.append(o.optString("l")).append(' ').append(o.optString("v"));
                    }
                    v.setTextViewText(R.id.w_sub, fresh ? (line.length() > 0 ? line.toString() : d.optString("sub", "")) : "Tap to open today");
                } else {
                    v.setTextViewText(R.id.w_week, d.optString("week", "Recomp"));
                    v.setTextViewText(R.id.w_sub, fresh ? d.optString("sub", "") : "Tap to open today's plan.");
                    canStart = fresh && d.optBoolean("canStart");
                    int[][] cells = {{R.id.w_c1, R.id.w_v1, R.id.w_p1, R.id.w_l1}, {R.id.w_c2, R.id.w_v2, R.id.w_p2, R.id.w_l2}, {R.id.w_c3, R.id.w_v3, R.id.w_p3, R.id.w_l3}};
                    if (st != null && st.length() > 0) {
                        v.setViewVisibility(R.id.w_stats, View.VISIBLE);
                        for (int i = 0; i < 3; i++) {
                            if (i < st.length()) {
                                JSONObject o = st.getJSONObject(i);
                                v.setViewVisibility(cells[i][0], View.VISIBLE);
                                v.setTextViewText(cells[i][1], o.optString("v"));
                                v.setProgressBar(cells[i][2], 100, Math.max(0, Math.min(100, o.optInt("p"))), false);
                                v.setTextViewText(cells[i][3], o.optString("l"));
                            } else v.setViewVisibility(cells[i][0], View.INVISIBLE);
                        }
                    } else v.setViewVisibility(R.id.w_stats, View.GONE);
                }
            } else if (small) v.setTextViewText(R.id.w_sub, "Open to set up");
        } catch (Exception e) { /* keep the default text */ }
        if (!small) {
            v.setViewVisibility(R.id.w_btn, canStart ? View.VISIBLE : View.GONE);
            v.setOnClickPendingIntent(R.id.w_btn, WidgetData.open(c, "start", 2));
        }
        v.setOnClickPendingIntent(R.id.w_root, WidgetData.open(c, "today", 1));
        return v;
    }
}

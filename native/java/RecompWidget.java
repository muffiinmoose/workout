package com.muffiinmoose.recomp;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.appwidget.AppWidgetProvider;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.view.View;
import android.widget.RemoteViews;
import org.json.JSONArray;
import org.json.JSONObject;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/** Home screen widget: today's plan and the week's rings, written by the app through WidgetBridge. */
public class RecompWidget extends AppWidgetProvider {
    @Override
    public void onUpdate(Context c, AppWidgetManager m, int[] ids) {
        for (int id : ids) m.updateAppWidget(id, build(c));
    }

    static void refresh(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        int[] ids = m.getAppWidgetIds(new ComponentName(c, RecompWidget.class));
        for (int id : ids) m.updateAppWidget(id, build(c));
    }

    private static PendingIntent open(Context c, String go, int code) {
        Intent i = new Intent(c, MainActivity.class);
        i.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        i.putExtra("recompGo", go);
        return PendingIntent.getActivity(c, code, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    static RemoteViews build(Context c) {
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.widget_recomp);
        SharedPreferences p = c.getSharedPreferences("recomp_widget", Context.MODE_PRIVATE);
        String json = p.getString("data", null);
        boolean canStart = false;
        try {
            if (json != null) {
                JSONObject d = new JSONObject(json);
                String today = new SimpleDateFormat("yyyy-MM-dd", Locale.US).format(new Date());
                boolean fresh = today.equals(d.optString("date"));
                int bg = R.drawable.widget_bg_ember;
                switch (d.optString("theme")) {
                    case "berry": bg = R.drawable.widget_bg_berry; break;
                    case "ocean": bg = R.drawable.widget_bg_ocean; break;
                    case "forest": bg = R.drawable.widget_bg_forest; break;
                    case "violet": bg = R.drawable.widget_bg_violet; break;
                    case "gold": bg = R.drawable.widget_bg_gold; break;
                }
                v.setInt(R.id.w_root, "setBackgroundResource", bg);
                v.setTextViewText(R.id.w_week, d.optString("week", "Recomp"));
                v.setTextViewText(R.id.w_title, fresh ? d.optString("title", "Recomp") : "New day");
                v.setTextViewText(R.id.w_sub, fresh ? d.optString("sub", "") : "Tap to open today's plan.");
                canStart = fresh && d.optBoolean("canStart");
                JSONArray st = fresh ? d.optJSONArray("stats") : null;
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
        } catch (Exception e) { /* keep the default text */ }
        v.setViewVisibility(R.id.w_btn, canStart ? View.VISIBLE : View.GONE);
        v.setOnClickPendingIntent(R.id.w_root, open(c, "today", 1));
        v.setOnClickPendingIntent(R.id.w_btn, open(c, "start", 2));
        return v;
    }
}

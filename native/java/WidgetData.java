package com.muffiinmoose.recomp;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.os.Build;
import android.os.Bundle;
import android.util.SizeF;
import android.widget.RemoteViews;
import org.json.JSONObject;
import java.util.HashMap;
import java.util.Map;

/** Shared bits for the three home screen widgets. Each widget has a full and a compact layout. */
final class WidgetData {
    private WidgetData() {}

    interface Builder { RemoteViews build(Context c, boolean small); }

    static JSONObject read(Context c) {
        String json = c.getSharedPreferences("recomp_widget", Context.MODE_PRIVATE).getString("data", null);
        try { return json == null ? null : new JSONObject(json); } catch (Exception e) { return null; }
    }

    static int background(JSONObject d) {
        switch (d == null ? "" : d.optString("theme")) {
            case "berry": return R.drawable.widget_bg_berry;
            case "ocean": return R.drawable.widget_bg_ocean;
            case "forest": return R.drawable.widget_bg_forest;
            case "violet": return R.drawable.widget_bg_violet;
            case "gold": return R.drawable.widget_bg_gold;
            default: return R.drawable.widget_bg_ember;
        }
    }

    static PendingIntent open(Context c, String go, int code) {
        Intent i = new Intent(c, MainActivity.class);
        i.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        i.putExtra("recompGo", go);
        return PendingIntent.getActivity(c, code, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
    }

    /** Android 12+ picks the layout that fits the widget's size by itself; older versions go by the size the launcher reports. */
    static RemoteViews views(Context c, AppWidgetManager m, int id, Builder b, float fullW, float fullH) {
        if (Build.VERSION.SDK_INT >= 31) {
            Map<SizeF, RemoteViews> map = new HashMap<>();
            map.put(new SizeF(1f, 1f), b.build(c, true));
            map.put(new SizeF(fullW, fullH), b.build(c, false));
            return new RemoteViews(map);
        }
        Bundle o = m.getAppWidgetOptions(id);
        int w = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, (int) fullW), h = o.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, (int) fullH);
        return b.build(c, w < fullW || h < fullH);
    }

    static void refreshAll(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new ComponentName(c, RecompWidget.class))) m.updateAppWidget(id, RecompWidget.views(c, m, id));
        for (int id : m.getAppWidgetIds(new ComponentName(c, StreakWidget.class))) m.updateAppWidget(id, StreakWidget.views(c, m, id));
        for (int id : m.getAppWidgetIds(new ComponentName(c, FastWidget.class))) m.updateAppWidget(id, FastWidget.views(c, m, id));
    }
}

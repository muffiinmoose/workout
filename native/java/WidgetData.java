package com.muffiinmoose.recomp;

import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import org.json.JSONObject;

/** Shared bits for the three home screen widgets. */
final class WidgetData {
    private WidgetData() {}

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

    static void refreshAll(Context c) {
        AppWidgetManager m = AppWidgetManager.getInstance(c);
        for (int id : m.getAppWidgetIds(new ComponentName(c, RecompWidget.class))) m.updateAppWidget(id, RecompWidget.build(c));
        for (int id : m.getAppWidgetIds(new ComponentName(c, StreakWidget.class))) m.updateAppWidget(id, StreakWidget.build(c));
        for (int id : m.getAppWidgetIds(new ComponentName(c, FastWidget.class))) m.updateAppWidget(id, FastWidget.build(c));
    }
}

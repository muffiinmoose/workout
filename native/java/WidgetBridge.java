package com.muffiinmoose.recomp;

import android.content.Context;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

/** Lets the app hand the widget its data, and tells the app which widget button opened it. */
@CapacitorPlugin(name = "RecompWidget")
public class WidgetBridge extends Plugin {
    static volatile String pending = null;

    @PluginMethod
    public void update(PluginCall call) {
        String data = call.getString("data");
        if (data == null) { call.reject("no data"); return; }
        getContext().getSharedPreferences("recomp_widget", Context.MODE_PRIVATE).edit().putString("data", data).apply();
        RecompWidget.refresh(getContext());
        call.resolve();
    }

    @PluginMethod
    public void takeAction(PluginCall call) {
        JSObject r = new JSObject();
        r.put("go", pending);
        pending = null;
        call.resolve(r);
    }
}

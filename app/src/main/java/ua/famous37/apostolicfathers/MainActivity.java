package ua.famous37.apostolicfathers;

import android.app.Activity;
import android.content.res.Configuration;
import android.webkit.JavascriptInterface;
import android.os.Bundle;
import android.os.Build;
import android.graphics.Color;
import android.view.View;
import android.view.WindowInsets;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.widget.FrameLayout;

public final class MainActivity extends Activity {
    private WebView web;
    private FrameLayout root;
    private boolean handlingBack;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(Color.TRANSPARENT);
        getWindow().setNavigationBarColor(Color.TRANSPARENT);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        root = new FrameLayout(this);
        web = new WebView(this);
        applyTheme((getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES ? "dark" : "light");
        root.addView(web, new FrameLayout.LayoutParams(-1,-1));
        root.setOnApplyWindowInsetsListener((v, insets) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets s = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(s.left,s.top,s.right,s.bottom);
            } else v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
            return insets;
        });
        setContentView(root);
        WebSettings settings = web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(false);
        settings.setAllowFileAccessFromFileURLs(false);
        settings.setAllowUniversalAccessFromFileURLs(false);
        settings.setBlockNetworkLoads(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { return true; }
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) { return true; }
        });
        web.addJavascriptInterface(new ThemeBridge(), "FathersAndroid");
        web.loadUrl("file:///android_asset/index.html");
    }
    private void applyTheme(String theme) {
        boolean dark = "dark".equals(theme);
        int color = Color.parseColor(dark ? "#17201c" : "sepia".equals(theme) ? "#eee1c7" : "#faf8f2");
        root.setBackgroundColor(color);
        if (web != null) web.setBackgroundColor(color);
        if (Build.VERSION.SDK_INT >= 29) {
            getWindow().setStatusBarContrastEnforced(false);
            getWindow().setNavigationBarContrastEnforced(false);
        }
        View decor = getWindow().getDecorView();
        int mask = View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR;
        if (Build.VERSION.SDK_INT >= 26) mask |= View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR;
        int flags = decor.getSystemUiVisibility();
        decor.setSystemUiVisibility(dark ? flags & ~mask : flags | mask);
    }
    public final class ThemeBridge {
        @JavascriptInterface public void theme(String theme) {
            if ("light".equals(theme) || "dark".equals(theme) || "sepia".equals(theme))
                runOnUiThread(() -> applyTheme(theme));
        }
    }
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        if (handlingBack) return;
        handlingBack = true;
        web.evaluateJavascript("window.appBack ? window.appBack() : false", result -> {
            handlingBack = false;
            if (!"true".equals(result) && !isFinishing()) finish();
        });
    }
    @Override protected void onPause() { web.evaluateJavascript("window.saveReading && window.saveReading()", null); super.onPause(); }
    @Override protected void onDestroy() { if(web!=null) { web.removeJavascriptInterface("FathersAndroid"); web.destroy(); web=null; } super.onDestroy(); }
}

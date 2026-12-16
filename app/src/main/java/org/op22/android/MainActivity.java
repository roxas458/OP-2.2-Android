package org.op22.android;

import android.app.Activity;
import android.content.Intent;
import android.database.Cursor;
import android.net.Uri;
import android.os.Bundle;
import android.provider.DocumentsContract;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class MainActivity extends Activity {
    private static final int PICK_FOLDER = 22, IMPORT_FOLDER = 23;
    private Button importData, launch;
    private static native String nativeProbe();
    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private TextView report;
    private Button select;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        int p = (int)(24 * getResources().getDisplayMetrics().density);
        layout.setPadding(p,p,p,p);
        TextView title = new TextView(this);
        title.setText("ОП-2.2 / Android");
        title.setTextSize(26);
        layout.addView(title);
        TextView stage = new TextView(this);
        stage.setText(BuildConfig.VERSION_NAME + " • Экспериментальная адаптация.");
        layout.addView(stage);
        TextView nativeStatus = new TextView(this);
        try {
            System.loadLibrary("op22_platform");
            nativeStatus.setText(nativeProbe());
        } catch (LinkageError e) {
            nativeStatus.setText("Native library error: " + e.getMessage());
        }
        layout.addView(nativeStatus);
        launch = new Button(this);
        launch.setText("Запустить экспериментальный движок");
        Intent game = new Intent().setClassName(this, "org.op22.android.GameActivity");
        if (game.resolveActivity(getPackageManager()) != null) {
            launch.setOnClickListener(v -> {
                java.io.File root = getExternalFilesDir(null);
                if (root == null || !new java.io.File(root, "fsgame.ltx").isFile()) {
                    report.setText("Для запуска требуется fsgame.ltx в папке приложения: " + root
                        + ". Используйте импорт игровых ресурсов ниже.");
                    return;
                }
                select.setEnabled(false);
                importData.setEnabled(false);
                launch.setEnabled(false);
                report.setText("Проверка и установка Vulkan-шейдеров...");
                worker.execute(() -> {
                    try {
                        int count = ShaderInstaller.install(getAssets(), root);
                        runOnUiThread(() -> {
                            if (isDestroyed() || isFinishing()) return;
                            report.setText("Проверено шейдеров: " + count + ". Запуск движка.");
                            select.setEnabled(true);
                            importData.setEnabled(true);
                            launch.setEnabled(true);
                            startActivity(game);
                        });
                    } catch (java.io.IOException | RuntimeException e) {
                        android.util.Log.e("OP22", "Shader preflight failed", e);
                        runOnUiThread(() -> {
                            if (isDestroyed() || isFinishing()) return;
                            report.setText("Ошибка подготовки шейдеров: " + e.getMessage());
                            select.setEnabled(true);
                            importData.setEnabled(true);
                            launch.setEnabled(true);
                        });
                    }
                });
            });
            layout.addView(launch);
        }
        select = new Button(this);
        select.setText("Выбрать папку ОП-2.2");
        select.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivityForResult(i, PICK_FOLDER);
        });
        layout.addView(select);
        importData = new Button(this);
        importData.setText("Импортировать игровые ресурсы (без перезаписи)");
        importData.setOnClickListener(v -> {
            Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT_TREE);
            i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            startActivityForResult(i, IMPORT_FOLDER);
        });
        layout.addView(importData);
        report = new TextView(this);
        report.setText("Выберите корневую папку оригинальной модификации.");
        layout.addView(report);
        ScrollView scroll = new ScrollView(this);
        scroll.addView(layout);
        setContentView(scroll);
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request,result,data);
        if ((request != PICK_FOLDER && request != IMPORT_FOLDER) || result != RESULT_OK || data == null || data.getData() == null) return;
        Uri uri = data.getData();
        select.setEnabled(false);
        importData.setEnabled(false);
        launch.setEnabled(false);
        report.setText(request == IMPORT_FOLDER ? "Копирование ресурсов. Не закрывайте приложение." : "Проверка содержимого папки...");
        worker.execute(() -> {
            String message;
            try { message = request == IMPORT_FOLDER ? new AssetInstaller(getContentResolver(), uri).install(getExternalFilesDir(null)) : inspect(uri); }
            catch (java.io.IOException | RuntimeException e) { android.util.Log.e("OP22", "Asset operation failed", e); message = "Ошибка: " + e.getMessage(); }
            final String output = message;
            runOnUiThread(() -> {
                if (!isDestroyed()) { report.setText(output); select.setEnabled(true); importData.setEnabled(true); launch.setEnabled(true); }
            });
        });
    }
    private String inspect(Uri tree) {
        Uri children = DocumentsContract.buildChildDocumentsUriUsingTree(tree,
                DocumentsContract.getTreeDocumentId(tree));
        String[] columns = {DocumentsContract.Document.COLUMN_DISPLAY_NAME,
                DocumentsContract.Document.COLUMN_MIME_TYPE};
        boolean config = false, gamedata = false;
        int archives = 0;
        try (Cursor c = getContentResolver().query(children, columns, null, null, null)) {
            if (c == null) return "Не удалось прочитать папку.";
            while (c.moveToNext()) {
                String name = c.getString(0);
                if (name == null) continue;
                name = name.toLowerCase(Locale.ROOT);
                boolean dir = DocumentsContract.Document.MIME_TYPE_DIR.equals(c.getString(1));
                config |= !dir && name.equals("fsgame.ltx");
                gamedata |= dir && name.equals("gamedata");
                if (!dir && name.matches(".*\\.(db[0-9a-z_]*|xdb|sq[0-9a-z_]*)")) archives++;
            }
        }
        return "fsgame.ltx: " + (config ? "найден" : "не найден")
                + "\ngamedata: " + (gamedata ? "найдена" : "не найдена")
                + "\nВозможных архивов .db*, .xdb, .sq*: " + archives
                + "\nПроверка только верхнего уровня. Совместимость не подтверждена.";
    }
    @Override protected void onDestroy() {
        worker.shutdownNow();
        super.onDestroy();
    }
}

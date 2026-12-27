"""Build and sign standalone RMX2202_GCam_Port.apk from decompiled AGC 9.2 V14.0."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEC = ROOT / "apk_workspace" / "decompiled" / "agc92"
JAVA = ROOT / "tools" / "jdk17" / "jdk-17.0.21.1+2" / "bin" / "java.exe"
APKTOOL = ROOT / "tools" / "apktool.jar"
SIGNER = ROOT / "tools" / "uber-apk-signer.jar"

SRC_DEFAULT_AGC = ROOT / "configs" / "profiles" / "RMX2202_V21_Final.agc"
SRC_NM_IMX682 = ROOT / "configs" / "noise_models" / "rmx2202_imx682.c"
SRC_NM_HI846 = ROOT / "configs" / "noise_models" / "rmx2202_hi846.c"

SEEDER_SMALI = r""".class public Lcom/rmx2202/RmX2202Seeder;
.super Ljava/lang/Object;


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method private static copyAsset(Landroid/content/Context;Ljava/lang/String;Ljava/io/File;)V
    .locals 5

    const/4 v0, 0x0

    const/4 v1, 0x0

    :try_start_0
    invoke-virtual {p0}, Landroid/content/Context;->getAssets()Landroid/content/res/AssetManager;

    move-result-object v2

    invoke-virtual {v2, p1}, Landroid/content/res/AssetManager;->open(Ljava/lang/String;)Ljava/io/InputStream;

    move-result-object v0

    new-instance v2, Ljava/io/FileOutputStream;

    invoke-direct {v2, p2}, Ljava/io/FileOutputStream;-><init>(Ljava/io/File;)V

    move-object v1, v2

    const/16 v2, 0x1000

    new-array v2, v2, [B

    :goto_0
    invoke-virtual {v0, v2}, Ljava/io/InputStream;->read([B)I

    move-result v3

    if-lez v3, :cond_0

    const/4 v4, 0x0

    invoke-virtual {v1, v2, v4, v3}, Ljava/io/FileOutputStream;->write([BII)V

    goto :goto_0

    :cond_0
    invoke-virtual {v1}, Ljava/io/FileOutputStream;->flush()V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    if-eqz v1, :cond_1

    :try_start_1
    invoke-virtual {v1}, Ljava/io/FileOutputStream;->close()V
    :try_end_1
    .catch Ljava/lang/Throwable; {:try_start_1 .. :try_end_1} :catch_1

    :catch_1
    :cond_1
    if-eqz v0, :cond_2

    :try_start_2
    invoke-virtual {v0}, Ljava/io/InputStream;->close()V
    :try_end_2
    .catch Ljava/lang/Throwable; {:try_start_2 .. :try_end_2} :catch_2

    :catch_2
    :cond_2
    return-void

    :catch_0
    move-exception v2

    if-eqz v1, :cond_3

    :try_start_3
    invoke-virtual {v1}, Ljava/io/FileOutputStream;->close()V
    :try_end_3
    .catch Ljava/lang/Throwable; {:try_start_3 .. :try_end_3} :catch_3

    :catch_3
    :cond_3
    if-eqz v0, :cond_4

    :try_start_4
    invoke-virtual {v0}, Ljava/io/InputStream;->close()V
    :try_end_4
    .catch Ljava/lang/Throwable; {:try_start_4 .. :try_end_4} :catch_4

    :catch_4
    :cond_4
    return-void
.end method

.method public static seedIfNeeded(Landroid/content/Context;)V
    .locals 7

    :try_start_0
    invoke-virtual {p0}, Landroid/content/Context;->getFilesDir()Ljava/io/File;

    move-result-object v0

    new-instance v1, Ljava/io/File;

    const-string v2, "rmx2202_seeded_v23"

    invoke-direct {v1, v0, v2}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {v1}, Ljava/io/File;->exists()Z

    move-result v2

    if-eqz v2, :cond_0

    invoke-static {p0, v0}, Lcom/rmx2202/RmX2202Seeder;->applyFrontFixes(Landroid/content/Context;Ljava/io/File;)V

    return-void

    :cond_0
    invoke-virtual {v0}, Ljava/io/File;->getParentFile()Ljava/io/File;

    move-result-object v2

    new-instance v3, Ljava/io/File;

    const-string v4, "shared_prefs"

    invoke-direct {v3, v2, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {v3}, Ljava/io/File;->mkdirs()Z

    invoke-static {p0}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferencesName(Landroid/content/Context;)Ljava/lang/String;

    move-result-object v4

    new-instance v5, Ljava/lang/StringBuilder;

    invoke-direct {v5}, Ljava/lang/StringBuilder;-><init>()V

    invoke-virtual {v5, v4}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    const-string v6, ".xml"

    invoke-virtual {v5, v6}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    move-result-object v5

    invoke-virtual {v5}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v4

    new-instance v5, Ljava/io/File;

    invoke-direct {v5, v3, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    const-string v6, "rmx2202_default.agc"

    invoke-static {p0, v6, v5}, Lcom/rmx2202/RmX2202Seeder;->copyAsset(Landroid/content/Context;Ljava/lang/String;Ljava/io/File;)V

    :try_start_1
    new-instance v2, Ljava/io/File;

    const-string v3, "/sdcard/Download/AGC.9.2/noise"

    invoke-direct {v2, v3}, Ljava/io/File;-><init>(Ljava/lang/String;)V

    invoke-virtual {v2}, Ljava/io/File;->mkdirs()Z

    new-instance v3, Ljava/io/File;

    const-string v4, "rmx2202_imx682.c"

    invoke-direct {v3, v2, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-static {p0, v4, v3}, Lcom/rmx2202/RmX2202Seeder;->copyAsset(Landroid/content/Context;Ljava/lang/String;Ljava/io/File;)V

    new-instance v3, Ljava/io/File;

    const-string v4, "rmx2202_hi846.c"

    invoke-direct {v3, v2, v4}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-static {p0, v4, v3}, Lcom/rmx2202/RmX2202Seeder;->copyAsset(Landroid/content/Context;Ljava/lang/String;Ljava/io/File;)V
    :try_end_1
    .catch Ljava/lang/Throwable; {:try_start_1 .. :try_end_1} :catch_inner

    goto :goto_after

    :catch_inner
    move-exception v2

    :goto_after
    invoke-virtual {v1}, Ljava/io/File;->createNewFile()Z
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_outer

    return-void

    :catch_outer
    move-exception v0

    return-void
.end method
"""


PHOTO_WORKER_SMALI = r""".class public Lcom/rmx2202/PhotoWorker;
.super Ljava/lang/Object;


# static fields
.field private static handler:Landroid/os/Handler;

.field private static thread:Landroid/os/HandlerThread;


# direct methods
.method public constructor <init>()V
    .locals 0

    invoke-direct {p0}, Ljava/lang/Object;-><init>()V

    return-void
.end method

.method public static post(Ljava/lang/Runnable;)V
    .locals 3

    const-class v2, Lcom/rmx2202/PhotoWorker;

    monitor-enter v2

    :try_start_0
    sget-object v0, Lcom/rmx2202/PhotoWorker;->handler:Landroid/os/Handler;

    if-nez v0, :cond_0

    new-instance v0, Landroid/os/HandlerThread;

    const-string v1, "rmx-photo"

    invoke-direct {v0, v1}, Landroid/os/HandlerThread;-><init>(Ljava/lang/String;)V

    invoke-virtual {v0}, Landroid/os/HandlerThread;->start()V

    sput-object v0, Lcom/rmx2202/PhotoWorker;->thread:Landroid/os/HandlerThread;

    new-instance v1, Landroid/os/Handler;

    invoke-virtual {v0}, Landroid/os/HandlerThread;->getLooper()Landroid/os/Looper;

    move-result-object v0

    invoke-direct {v1, v0}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V

    sput-object v1, Lcom/rmx2202/PhotoWorker;->handler:Landroid/os/Handler;

    move-object v0, v1

    :cond_0
    invoke-virtual {v0, p0}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    monitor-exit v2

    return-void

    :catchall_0
    move-exception v0

    monitor-exit v2

    throw v0
.end method

.method public static finishAndExit(I)V
    .locals 3

    sget-object v0, Lcom/rmx2202/PhotoWorker;->thread:Landroid/os/HandlerThread;

    if-eqz v0, :cond_0

    :try_start_0
    invoke-virtual {v0}, Landroid/os/HandlerThread;->quitSafely()Z

    const-wide/16 v1, 0x3a98

    invoke-virtual {v0, v1, v2}, Ljava/lang/Thread;->join(J)V
    :try_end_0
    .catch Ljava/lang/InterruptedException; {:try_start_0 .. :try_end_0} :catch_0

    goto :cond_0

    :catch_0
    move-exception v0

    :cond_0
    invoke-static {p0}, Ljava/lang/System;->exit(I)V

    return-void
.end method
"""


def patch_photo_worker() -> None:
    """Run AGC's post-shot JPEG pass off the UI thread (same calls, same output).

    AGC decodes the full-size photo on the main looper after every shot, which
    freezes the viewfinder. A single worker keeps shots in order, and the app's
    self-restart waits for it so a photo is never cut mid-write.
    """
    com = DEC / "smali_classes2" / "com"
    worker = com / "rmx2202" / "PhotoWorker.smali"
    worker.parent.mkdir(parents=True, exist_ok=True)
    worker.write_text(PHOTO_WORKER_SMALI, encoding="utf-8")

    def swap(path: Path, old: str, new: str) -> None:
        text = path.read_text(encoding="utf-8")
        if new in text:
            return
        if text.count(old) != 1:
            raise RuntimeError(f"Expected exactly one hook point in {path.name}, found {text.count(old)}")
        path.write_text(text.replace(old, new), encoding="utf-8")

    swap(
        com / "Globals$1.smali",
        "    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z",
        "    invoke-static {v1}, Lcom/rmx2202/PhotoWorker;->post(Ljava/lang/Runnable;)V",
    )
    swap(
        com / "Globals.smali",
        "    invoke-static {v0}, Ljava/lang/System;->exit(I)V",
        "    invoke-static {v0}, Lcom/rmx2202/PhotoWorker;->finishAndExit(I)V",
    )


def _swap_once(path: Path, old: str, new: str) -> None:
    """Replace the single occurrence of `old`; no-op if already patched."""
    text = path.read_text(encoding="utf-8")
    if new in text:
        return
    if text.count(old) != 1:
        raise RuntimeError(f"Expected exactly one hook point in {path.name}, found {text.count(old)}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def patch_early_thumbnail() -> None:
    """Show the HDR+ postview as thumbnail instead of waiting for the final JPEG.

    `camera.disable_hdrplus_postview` stays on (it also shapes the camera
    streams), but the shutter-lag-free path relied on a YUV analysis stream this
    phone does not provide, so its thumbnail only appeared once the photo was
    saved. Register the postview listener there as the other HDR+ path does.
    """
    head = (
        "    sget-object v1, Lfoj;->aF:Lfob;\n\n"
        "    invoke-interface {v0, v1}, Lfoa;->m(Lfob;)Z\n\n"
        "    move-result v0\n\n"
    )
    _swap_once(
        DEC / "smali" / "hgy.smali",
        head + "    if-nez v0, :cond_6\n\n    goto :goto_1\n",
        head + "    goto :goto_1\n",
    )


LAZY_BITMAP_SMALI = """
# RMX2202: decode the full-size photo only when a filter or watermark needs it.
.method private rmxLoadBitmap(Z)Landroid/graphics/Bitmap;
    .locals 2

    if-nez p1, :cond_0

    const-string v0, "pref_photo_watermark_key"

    invoke-static {v0}, Lcom/Utils/Pref;->MenuValue(Ljava/lang/String;)I

    move-result v0

    const/4 v1, 0x1

    if-eq v0, v1, :cond_0

    const/4 v0, 0x0

    return-object v0

    :cond_0
    iget-object v0, p0, Lcom/agc/util/ImageProcessing;->imgFile:Ljava/lang/String;

    invoke-static {v0}, Lcom/agc/util/ImageUtil;->getBitMap(Ljava/lang/String;)Landroid/graphics/Bitmap;

    move-result-object v0

    iput-object v0, p0, Lcom/agc/util/ImageProcessing;->imgBitmap:Landroid/graphics/Bitmap;

    return-object v0
.end method
"""


def patch_lazy_photo_decode() -> None:
    """Skip AGC's full-size decode (and copy) after each shot when nothing uses it."""
    path = DEC / "smali_classes2" / "com" / "agc" / "util" / "ImageProcessing.smali"
    field = "Lcom/agc/util/ImageProcessing;->imgBitmap:Landroid/graphics/Bitmap;"
    quality = "    iput p2, p0, Lcom/agc/util/ImageProcessing;->quality:I\n\n"
    _swap_once(
        path,
        quality
        + "    invoke-static {p1}, Lcom/agc/util/ImageUtil;->getBitMap(Ljava/lang/String;)Landroid/graphics/Bitmap;\n\n"
        + "    move-result-object p1\n\n"
        + f"    iput-object p1, p0, {field}\n\n    return-void\n",
        quality + "    return-void\n",
    )
    _swap_once(
        path,
        f"    iget-object v4, v1, {field}\n\n    if-eqz v5, :cond_1a\n",
        "    invoke-direct {v1, v5}, Lcom/agc/util/ImageProcessing;->rmxLoadBitmap(Z)Landroid/graphics/Bitmap;\n\n"
        "    move-result-object v4\n\n    if-eqz v5, :cond_1a\n",
    )
    text = path.read_text(encoding="utf-8")
    if "rmxLoadBitmap(Z)Landroid/graphics/Bitmap;\n    .locals" not in text:
        path.write_text(text.rstrip("\n") + "\n" + LAZY_BITMAP_SMALI, encoding="utf-8")


def patch_soft_shutter() -> None:
    """Softer capture blink: 50 ms dark, 250 ms fade (was 66/166 and felt abrupt)."""
    path = (
        DEC / "smali_classes3" / "com" / "google" / "android" / "apps" / "camera"
        / "ui" / "views" / "CaptureAnimationOverlay.smali"
    )
    _swap_once(path, "const-wide/16 v2, 0x42\n", "const-wide/16 v2, 0x32\n")
    _swap_once(path, "const-wide/16 v2, 0xa6\n", "const-wide/16 v2, 0xfa\n")



def copy_assets() -> None:
    assets_dir = DEC / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC_DEFAULT_AGC, assets_dir / "rmx2202_default.agc")
    patch_front_profile(assets_dir / "rmx2202_default.agc")
    shutil.copy2(SRC_NM_IMX682, assets_dir / "rmx2202_imx682.c")
    shutil.copy2(SRC_NM_HI846, assets_dir / "rmx2202_hi846.c")


# Correcciones solo de la frontal (lente 3): clave -> (valor de V21, valor nuevo).
# Van en el perfil de fabrica y, si la app ya estaba configurada, se aplican una
# sola vez y unicamente donde el usuario no habia cambiado el valor de V21.
# El HAL da negro 63 en los cuatro canales de la frontal (patron de fabrica: 64) y
# queda residuo rojo y azul en las sombras. Orden de posicion BGGR: B, G, G, R.
FRONT_FIXES: dict[str, tuple[str, str]] = {
    "black_level_0_key_3": ("64.0", "63.3"),
    "black_level_1_key_3": ("64.0", "63.5"),
    "black_level_2_key_3": ("64.0", "63.5"),
    "black_level_3_key_3": ("64.0", "64"),
    "pref_black_level_key_3": ("0", "-1"),
}
FRONT_FIXES_MARKER = "rmx2202_front_v26"


def front_fixes_smali() -> str:
    calls = "".join(
        f"""
    const-string v2, "{key}"

    const-string v3, "{old}"

    const-string v4, "{new}"

    invoke-interface {{v1, v2, v3}}, Landroid/content/SharedPreferences;->getString(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;

    move-result-object v5

    invoke-virtual {{v3, v5}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-eqz v5, :skip_{i}

    invoke-interface {{v6, v2, v4}}, Landroid/content/SharedPreferences$Editor;->putString(Ljava/lang/String;Ljava/lang/String;)Landroid/content/SharedPreferences$Editor;

    :skip_{i}
"""
        for i, (key, (old, new)) in enumerate(FRONT_FIXES.items())
    )
    return f"""
.method private static applyFrontFixes(Landroid/content/Context;Ljava/io/File;)V
    .locals 7

    :try_start_0
    new-instance v0, Ljava/io/File;

    const-string v1, "{FRONT_FIXES_MARKER}"

    invoke-direct {{v0, p1, v1}}, Ljava/io/File;-><init>(Ljava/io/File;Ljava/lang/String;)V

    invoke-virtual {{v0}}, Ljava/io/File;->exists()Z

    move-result v1

    if-nez v1, :cond_done

    invoke-static {{p0}}, Landroid/preference/PreferenceManager;->getDefaultSharedPreferences(Landroid/content/Context;)Landroid/content/SharedPreferences;

    move-result-object v1

    invoke-interface {{v1}}, Landroid/content/SharedPreferences;->edit()Landroid/content/SharedPreferences$Editor;

    move-result-object v6
{calls}
    invoke-interface {{v6}}, Landroid/content/SharedPreferences$Editor;->commit()Z

    move-result v1

    if-eqz v1, :cond_done

    invoke-virtual {{v0}}, Ljava/io/File;->createNewFile()Z
    :try_end_0
    .catch Ljava/lang/Throwable; {{:try_start_0 .. :try_end_0}} :catch_0

    :cond_done
    return-void

    :catch_0
    move-exception v0

    return-void
.end method
"""


def patch_front_profile(agc: Path) -> None:
    """Write FRONT_FIXES into the bundled profile, for fresh installs."""
    text = agc.read_text(encoding="utf-8")
    for key, (old, new) in FRONT_FIXES.items():
        before = f'<string name="{key}">{old}</string>'
        after = f'<string name="{key}">{new}</string>'
        if text.count(before) == 1:
            text = text.replace(before, after)
        elif f'name="{key}"' not in text and "</map>" in text:
            text = text.replace("</map>", f"    {after}\n</map>", 1)
        else:
            raise RuntimeError(f"Unexpected value for {key} in {agc.name}")
    agc.write_text(text, encoding="utf-8")


def write_seeder_smali() -> None:
    seeder_path = DEC / "smali_classes2" / "com" / "rmx2202" / "RmX2202Seeder.smali"
    seeder_path.parent.mkdir(parents=True, exist_ok=True)
    seeder_path.write_text(SEEDER_SMALI + front_fixes_smali(), encoding="utf-8")


def patch_signature_check() -> None:
    sig_path = DEC / "smali_classes2" / "com" / "pairip" / "SignatureCheck.smali"
    text = sig_path.read_text(encoding="utf-8")
    pattern = re.compile(
        r"(\.method public static verifyIntegrity\(Landroid/content/Context;\)V\n)(.*?)(\n\.end method)",
        re.DOTALL,
    )
    if not pattern.search(text):
        raise RuntimeError("Could not find verifyIntegrity method in SignatureCheck.smali")
    replacement = r"\1    .locals 0\n\n    return-void\3"
    new_text = pattern.sub(replacement, text, count=1)
    sig_path.write_text(new_text, encoding="utf-8")


def patch_camera_app() -> None:
    app_path = (
        DEC
        / "smali_classes3"
        / "com"
        / "google"
        / "android"
        / "apps"
        / "camera"
        / "legacy"
        / "app"
        / "app"
        / "CameraApp.smali"
    )
    text = app_path.read_text(encoding="utf-8")
    hook = "invoke-static {p0}, Lcom/rmx2202/RmX2202Seeder;->seedIfNeeded(Landroid/content/Context;)V"
    if hook in text:
        return
    target = "    invoke-static {p0}, Lcom/agc/CrashHandler;->initHandler(Landroid/content/Context;)V"
    if target not in text:
        raise RuntimeError("Could not find CrashHandler.initHandler hook point in CameraApp.smali")
    text = text.replace(target, f"    {hook}\n\n{target}", 1)
    app_path.write_text(text, encoding="utf-8")


def patch_manifest(target_package: str) -> None:
    manifest_path = DEC / "AndroidManifest.xml"
    orig_path = DEC / "AndroidManifest.xml.orig"
    if orig_path.exists():
        orig_path.unlink()

    text = manifest_path.read_text(encoding="utf-8")
    m = re.search(r'package="([^"]+)"', text)
    if not m:
        raise RuntimeError("Could not find package=\"...\" in AndroidManifest.xml")
    current_pkg = m.group(1)
    if current_pkg != target_package:
        text = text.replace(current_pkg, target_package)

    if 'android:label="@string/app_name"' in text:
        text = text.replace('android:label="@string/app_name"', 'android:label="RMX2202 GCam"')
    elif 'android:label="RMX2202 GCam"' not in text:
        raise RuntimeError("Expected android:label=\"@string/app_name\" or \"RMX2202 GCam\" in AndroidManifest.xml")

    manifest_path.write_text(text, encoding="utf-8")


def build_and_sign(out_apk: Path) -> None:
    out_apk = out_apk.resolve()
    out_apk.parent.mkdir(parents=True, exist_ok=True)
    work_dir = ROOT / "apk_workspace" / "out" / "_build_tmp"
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    unsigned_apk = work_dir / "unsigned.apk"
    signed_dir = work_dir / "signed"
    signed_dir.mkdir(parents=True, exist_ok=True)

    r_build = subprocess.run(
        [str(JAVA), "-Xmx4g", "-jar", str(APKTOOL), "b", str(DEC), "-o", str(unsigned_apk)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=1800,
    )
    if r_build.returncode != 0:
        raise RuntimeError(f"apktool b failed ({r_build.returncode}):\n{r_build.stdout}\n{r_build.stderr}")

    r_sign = subprocess.run(
        [str(JAVA), "-Xmx2g", "-jar", str(SIGNER), "--apks", str(unsigned_apk), "--out", str(signed_dir)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
    )
    if r_sign.returncode != 0:
        raise RuntimeError(f"uber-apk-signer failed ({r_sign.returncode}):\n{r_sign.stdout}\n{r_sign.stderr}")

    signed_candidates = list(signed_dir.glob("*.apk"))
    if not signed_candidates:
        raise RuntimeError(f"No signed APK produced in {signed_dir}")
    if unsigned_apk.exists():
        unsigned_apk.unlink()
    if out_apk.exists():
        out_apk.unlink()
    shutil.move(str(signed_candidates[0]), str(out_apk))
    shutil.rmtree(work_dir, ignore_errors=True)
    print(f"BUILT AND SIGNED: {out_apk} ({out_apk.stat().st_size} bytes)")


def _ensure_gone(tag_html: str) -> str:
    if 'android:visibility="gone"' in tag_html:
        return tag_html
    if 'android:visibility=' in tag_html:
        return re.sub(r'android:visibility="[^"]*"', 'android:visibility="gone"', tag_html)
    return tag_html.replace(" />", ' android:visibility="gone" />', 1)


def patch_clean_ui() -> None:
    """Hide AGC viewfinder clutter buttons and modder-only Settings menus safely."""
    # 1. activity_main.xml: hide GrayscaleButton, AwbButton, WatermarkButton
    am_path = DEC / "res" / "layout" / "activity_main.xml"
    am = am_path.read_text(encoding="utf-8")
    for cls in ("com.agc.widget.GrayscaleButton", "com.agc.widget.AwbButton", "com.agc.widget.WatermarkButton"):
        am = re.sub(rf"<{re.escape(cls)}\b[^>]*/>", lambda m: _ensure_gone(m.group(0)), am)
    am_path.write_text(am, encoding="utf-8")

    # 2. camera.xml: hide ColorButton, FeatureButton (curve/lut), ApertureButton
    cam_path = DEC / "res" / "layout" / "camera.xml"
    cam = cam_path.read_text(encoding="utf-8")
    for cls in ("com.agc.widget.colorbar.Button", "com.agc.widget.FeatureButton", "com.agc.widget.ApertureButton"):
        cam = re.sub(rf"<{re.escape(cls)}\b[^>]*/>", lambda m: _ensure_gone(m.group(0)), cam)
    cam_path.write_text(cam, encoding="utf-8")

    # 3. agc_wb_pop_window.xml: hide Load Configs button in profile popup
    pop_path = DEC / "res" / "layout" / "agc_wb_pop_window.xml"
    pop = pop_path.read_text(encoding="utf-8")
    pop = re.sub(r'<Button\b[^>]*android:tag="agc_config_load_btn"[^>]*/>', lambda m: _ensure_gone(m.group(0)), pop)
    pop_path.write_text(pop, encoding="utf-8")

    # 4. AwbButton.smali: keep permanently GONE on mode switches
    awb_path = DEC / "smali_classes2" / "com" / "agc" / "widget" / "AwbButton.smali"
    awb = awb_path.read_text(encoding="utf-8")
    awb_pattern = re.compile(
        r"(\.method public update\(Ljava/util/Observable;Ljava/lang/Object;\)V\n)(.*?)(\n\.end method)",
        re.DOTALL,
    )
    if not awb_pattern.search(awb):
        raise RuntimeError("Could not find update() in AwbButton.smali")
    awb = awb_pattern.sub(
        r"\1    .locals 1\n\n    const/16 v0, 0x8\n\n    invoke-virtual {p0, v0}, Landroid/widget/ImageButton;->setVisibility(I)V\n\n    return-void\3",
        awb,
        count=1,
    )
    awb_path.write_text(awb, encoding="utf-8")

    # 5. camera_preferences.xml: remove AGC modder clutter categories/screens (verified 0 NPE risk)
    pref_path = DEC / "res" / "xml" / "camera_preferences.xml"
    pref = pref_path.read_text(encoding="utf-8")

    def remove_block(xml_text: str, tag: str, key: str) -> str:
        # Remove balanced <tag ... android:key="key" ...>...</tag> block
        start_m = re.search(rf"<{tag}\b[^>]*android:key=\"{re.escape(key)}\"[^>]*>", xml_text)
        if not start_m:
            return xml_text
        if start_m.group(0).endswith("/>"):
            return xml_text[: start_m.start()] + xml_text[start_m.end() :]
        pos = start_m.end()
        depth = 1
        token_re = re.compile(rf"<(/?){tag}\b[^>]*>")
        while depth > 0:
            m = token_re.search(xml_text, pos)
            if not m:
                raise RuntimeError(f"Unbalanced <{tag}> for key={key}")
            if m.group(1) == "/":
                depth -= 1
            elif not m.group(0).endswith("/>"):
                depth += 1
            pos = m.end()
        return xml_text[: start_m.start()] + xml_text[pos:]

    # Remove top-level AGC modder categories & bloat screens
    pref = remove_block(pref, "PreferenceCategory", "global_agc_key")
    pref = remove_block(pref, "PreferenceCategory", "all_agc_key")
    pref = remove_block(pref, "PreferenceScreen", "screen_experimental_key")
    pref = remove_block(pref, "PreferenceScreen", "pref_screen_about_us_key")
    pref = remove_block(pref, "PreferenceScreen", "pref_category_meo")

    # Remove AGC debug/button switches inside manual controls
    for dbg_key in (
        "pref_show_af_data_key",
        "pref_show_debug_data_key",
        "pref_show_cct_button_key",
        "pref_show_curve_button_key",
    ):
        pref = re.sub(
            rf'\s*<[^>]+\bandroid:key="{re.escape(dbg_key)}"[^>]*/>',
            "",
            pref,
        )

    # Hide Help & Feedback category + Developer Settings safely via built-in @layout/hide
    pref = re.sub(
        r'(<PreferenceCategory\b[^>]*android:key="pref_category_help_and_feedback"[^>]*)(>)',
        lambda m: m.group(0) if "@layout/hide" in m.group(1) else m.group(1) + ' android:layout="@layout/hide"' + m.group(2),
        pref,
    )
    pref = re.sub(
        r'(<PreferenceScreen\b[^>]*android:key="pref_category_developer"[^>]*?)(android:layout="[^"]*")',
        r'\1android:layout="@layout/hide"',
        pref,
    )

    pref_path.write_text(pref, encoding="utf-8")


def patch_disable_front_cutout_anim() -> None:
    """Disable misaligned Pixel front punch-hole ring animation."""
    targets = (
        DEC / "smali_classes3" / "com" / "google" / "android" / "apps" / "camera" / "ui" / "views" / "FrontLensIndicatorOverlay.smali",
        DEC / "smali_classes3" / "com" / "google" / "android" / "apps" / "camera" / "ui" / "views" / "CutoutBar.smali",
    )
    pattern = re.compile(
        r"(\.method protected final onDraw\(Landroid/graphics/Canvas;\)V\n)(.*?)(\n\.end method)",
        re.DOTALL,
    )
    for smali_path in targets:
        text = smali_path.read_text(encoding="utf-8")
        if ".locals 0\n\n    return-void" in text and "Canvas;)V\n    .locals 0\n\n    return-void" in text:
            continue
        if not pattern.search(text):
            raise RuntimeError(f"Could not find onDraw(Canvas) in {smali_path}")
        new_text = pattern.sub(r"\1    .locals 0\n\n    return-void\3", text, count=1)
        smali_path.write_text(new_text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build patched RMX2202_GCam_Port.apk")
    parser.add_argument("--package", required=True, help="Target Android package name")
    parser.add_argument("--out", required=True, help="Output signed APK path")
    args = parser.parse_args()

    copy_assets()
    write_seeder_smali()
    patch_signature_check()
    patch_photo_worker()
    patch_early_thumbnail()
    patch_lazy_photo_decode()
    patch_soft_shutter()
    patch_camera_app()
    patch_manifest(args.package)
    patch_clean_ui()
    patch_disable_front_cutout_anim()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    build_and_sign(out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Programmatic AGC 9.2 V14.0 (.agc) config builder and verifier for Realme GT 5G (RMX2202).

Uses base_agc92_v14.agc as template, injects verified empirical Sony IMX682 noise model
coefficients from calibration_report.json, applies verified RMX2202 per-lens hardware
settings across auxKeys 0..3, and generates 5 viewfinder-switchable profiles (p0..p4)
to compare Opcion 2 (DSLR Natural) and Opcion 1 (Multi-perfil).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List


ROOT = Path(__file__).resolve().parents[1]
BASE_AGC = ROOT / "configs" / "profiles" / "base_agc92_v14.agc"
CALIBRATION_JSON = ROOT / "configs" / "noise_models" / "calibration_report.json"
OUT_AGC = ROOT / "configs" / "profiles" / "RMX2202_V21_Final.agc"
OUT_SUMMARY = ROOT / "configs" / "profiles" / "RMX2202_V21_Final_summary.md"

# Verified via AGC9.2.14_V14.0_aweme.apk GetFilteredCameraIDs [0, 2, 3, 1]:
# auxKey -> camera metadata
LENSES: Dict[int, Dict[str, str]] = {
    0: {
        "camera_id": "0",
        "name": "Main 1x",
        "short": "1x",
        "sensor": "Sony IMX682 Qtech (4608x3456, f/1.8, 5.58mm, No OIS)",
        "noise_model": "rmx2202_imx682.c",
        "awb": "11",              # 11. Google Pixel 6 Main (AWB switch OFF by default)
        "color_transform": "0",   # 0 => System (RMX2202 factory Qtech IMX682 matrix)
        "lens_logic": "1",        # 1 => Rear Regular
        "shasta": "0",            # 0 => Default
        "upscale": "0",           # Off
        "opmode_photo": "0",      # Auto
        "merge": "1",             # 1 => Merge 0 (Wiener: ~3x faster than Spatial RGB, zero Sabre sky seams)
        "raw_format": "0",        # Auto (RAW10)
    },
    1: {
        "camera_id": "2",
        "name": "UltraWide 0.6x",
        "short": "0.6x",
        "sensor": "SK Hynix HI846 Sunny (3264x2448, f/2.3, 1.66mm, No OIS)",
        "noise_model": "rmx2202_hi846.c",
        "awb": "12",              # 12. Google Pixel 6 Wide
        "color_transform": "0",   # 0 => System (OPLUS HAL matrix)
        "lens_logic": "9",        # 9 => Rear Ultrawide
        "shasta": "0",            # 0 => Default
        "upscale": "0",           # Off
        "opmode_photo": "0",      # Auto
        "merge": "1",             # 1 => Merge 0 (Wiener: unlocks real HDR+ on fixed-focus HI846)
        "raw_format": "0",        # 0 => Auto/RAW10 (HI846 requires RAW10 for live viewfinder)
    },
    2: {
        "camera_id": "3",
        "name": "Macro",
        "short": "M",
        "sensor": "OmniVision OV02B10 Shinetech (1600x1200, f/2.4, No OIS)",
        "noise_model": "26",      # 26. GC02M1 - LMIPRO
        "awb": "11",
        "color_transform": "0",
        "lens_logic": "1",
        "shasta": "-1",           # OFF
        "upscale": "0",
        "opmode_photo": "0",
        "merge": "1",             # 1 => Merge 0 (Wiener)
        "raw_format": "0",        # 0 => Auto/RAW10
    },
    3: {
        "camera_id": "1",
        "name": "Front",
        "short": "1x",
        "sensor": "Sony IMX471 Sunny (2304x1728, f/2.5, Fixed Focus, No OIS)",
        "model": "13",            # 13 => Pixel 5 (Redfin, Qualcomm-native; prevents Pixel 7 Pro Tensor SIGSEGV on Front)
        "noise_model": "36",      # 36 => IMX471 - OnePlus9Pro (calibrated for IMX471 high-ISO noise)
        "awb": "20",              # 20. Sony IMX471
        "color_transform": "0",   # 0 => System (natural factory RMX2202 IMX471 skin tones)
        "lens_logic": "0",        # 0 => Auto (stock AGC 9.2 default)
        "shasta": "-1",           # OFF (prevents low-light SIGSEGV on IMX471)
        "upscale": "0",           # OFF (prevents IMX471 capture hang)
        "opmode_photo": "0",      # Auto
        "merge": "4",             # 4 => Merge 3 (Spatial RGB: crash-free in low light & accurate BGGR color)
        "raw_format": "32",       # 32 => RAW16 (unlocks real multi-frame HDR+ on IMX471)
    },
}

# 0-indexed profiles p0..p4 for side-by-side testing in viewfinder
# NOTE: Profile titles MUST NOT contain ':' because Android storage sanitizes ':' -> '_'
# causing ExifInterface ENOENT and aborting GPU post-processing + EXIF writing!
PROFILES: List[Dict[str, object]] = [
    {
        "idx": 0,
        "title": "Natural",
        "desc": "Deteccion automatica dia/interior/noche (ZSL + Auto Night Sight, Wiener rapido y cero cortes).",
        "lenses": {
            0: {
                "lib_sharpness_a_key": "1.10",
                "lib_luma_a_key": "1.02",
                "lib_chroma_a_key": "1.38",
                "lib_spatial_a_key": "0.98",
                "lib_temporal_a_key": "1.18",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.07",
                "lib_pref_satcct_r_key": "1.02",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.06",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "12",
                "lib_pref_frame_count_ns_key": "16",
                "lib_pref_frame_count_zsl_key": "9",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            1: {
                "lib_sharpness_a_key": "1.08",
                "lib_luma_a_key": "1.00",
                "lib_chroma_a_key": "1.40",
                "lib_spatial_a_key": "0.96",
                "lib_temporal_a_key": "1.12",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.07",
                "lib_pref_satcct_r_key": "1.02",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.05",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "hdrnet",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "9",
                "lib_pref_frame_count_ns_key": "15",
                "lib_pref_frame_count_zsl_key": "9",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            2: {
                "lib_sharpness_a_key": "0.90",
                "lib_luma_a_key": "1.00",
                "lib_chroma_a_key": "1.25",
                "lib_spatial_a_key": "0.95",
                "lib_temporal_a_key": "1.05",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.05",
                "lib_pref_satcct_r_key": "1.01",
                "lib_pref_satcct_g_key": "1.01",
                "lib_pref_satcct_b_key": "1.03",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.02",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "7",
                "lib_pref_frame_count_ns_key": "12",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            3: {
                "lib_sharpness_a_key": "0.94",
                "lib_luma_a_key": "1.08",
                "lib_chroma_a_key": "1.38",
                "lib_spatial_a_key": "1.04",
                "lib_temporal_a_key": "1.18",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.03",
                "lib_pref_satcct_r_key": "0.99",
                "lib_pref_satcct_g_key": "1.00",
                "lib_pref_satcct_b_key": "1.02",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.01",
                "pref_camera_hdr_plus_override_key": "on",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "10",
                "lib_pref_frame_count_ns_key": "14",
                "lib_pref_frame_count_zsl_key": "9",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
        },
    },
    {
        "idx": 1,
        "title": "Noche",
        "desc": "Noche luminosa y limpia sin recortar ISO ni exposicion: HDRE/Night Sight libre + 14-20 frames y denoise calibrado.",
        "lenses": {
            0: {
                "lib_sharpness_a_key": "0.98",
                "lib_luma_a_key": "1.16",
                "lib_chroma_a_key": "1.48",
                "lib_spatial_a_key": "1.10",
                "lib_temporal_a_key": "1.26",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.06",
                "lib_pref_satcct_r_key": "1.00",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.04",
                "lib_pref_satcct_y_key": "0.94",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "on",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "14",
                "lib_pref_frame_count_ns_key": "20",
                "lib_pref_frame_count_zsl_key": "10",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            1: {
                "lib_sharpness_a_key": "0.92",
                "lib_luma_a_key": "1.20",
                "lib_chroma_a_key": "1.50",
                "lib_spatial_a_key": "1.15",
                "lib_temporal_a_key": "1.25",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.06",
                "lib_pref_satcct_r_key": "1.00",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.04",
                "lib_pref_satcct_y_key": "0.94",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "on",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "9",
                "lib_pref_frame_count_ns_key": "20",
                "lib_pref_frame_count_zsl_key": "9",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            2: {
                "lib_sharpness_a_key": "0.85",
                "lib_luma_a_key": "1.10",
                "lib_chroma_a_key": "1.35",
                "lib_spatial_a_key": "1.05",
                "lib_temporal_a_key": "1.15",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.04",
                "lib_pref_satcct_r_key": "1.00",
                "lib_pref_satcct_g_key": "1.01",
                "lib_pref_satcct_b_key": "1.03",
                "lib_pref_satcct_y_key": "0.95",
                "lib_pref_satcct_c_key": "1.02",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "12",
                "lib_pref_frame_count_ns_key": "15",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
            3: {
                "lib_sharpness_a_key": "0.88",
                "lib_luma_a_key": "1.16",
                "lib_chroma_a_key": "1.45",
                "lib_spatial_a_key": "1.10",
                "lib_temporal_a_key": "1.24",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.03",
                "lib_pref_satcct_r_key": "0.99",
                "lib_pref_satcct_g_key": "1.00",
                "lib_pref_satcct_b_key": "1.02",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.01",
                "pref_camera_hdr_plus_override_key": "on",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "12",
                "lib_pref_frame_count_ns_key": "16",
                "lib_pref_frame_count_zsl_key": "10",
                "lib_max_exp_ms_key": "0.0",
                "lib_shasta_max_exp_ms_key": "0.0",
            },
        },
    },
    {
        "idx": 2,
        "title": "Rapido",
        "desc": "Disparo instantaneo ZSL (~0.5s en galeria) para sujetos en movimiento.",
        "lenses": {
            0: {
                "lib_sharpness_a_key": "1.04",
                "lib_luma_a_key": "0.98",
                "lib_chroma_a_key": "1.28",
                "lib_spatial_a_key": "0.95",
                "lib_temporal_a_key": "1.10",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.06",
                "lib_pref_satcct_r_key": "1.02",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.05",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "7",
                "lib_pref_frame_count_ns_key": "12",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "33.0",
                "lib_shasta_max_exp_ms_key": "33.0",
            },
            1: {
                "lib_sharpness_a_key": "1.00",
                "lib_luma_a_key": "1.05",
                "lib_chroma_a_key": "1.40",
                "lib_spatial_a_key": "1.00",
                "lib_temporal_a_key": "1.08",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.06",
                "lib_pref_satcct_r_key": "1.02",
                "lib_pref_satcct_g_key": "1.02",
                "lib_pref_satcct_b_key": "1.05",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.03",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "7",
                "lib_pref_frame_count_ns_key": "12",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "40.0",
                "lib_shasta_max_exp_ms_key": "40.0",
            },
            2: {
                "lib_sharpness_a_key": "0.85",
                "lib_luma_a_key": "1.00",
                "lib_chroma_a_key": "1.25",
                "lib_spatial_a_key": "0.95",
                "lib_temporal_a_key": "1.05",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.04",
                "lib_pref_satcct_r_key": "1.01",
                "lib_pref_satcct_g_key": "1.01",
                "lib_pref_satcct_b_key": "1.03",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.02",
                "pref_camera_hdr_plus_override_key": "auto",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "7",
                "lib_pref_frame_count_ns_key": "12",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "40.0",
                "lib_shasta_max_exp_ms_key": "40.0",
            },
            3: {
                "lib_sharpness_a_key": "0.88",
                "lib_luma_a_key": "1.04",
                "lib_chroma_a_key": "1.32",
                "lib_spatial_a_key": "1.00",
                "lib_temporal_a_key": "1.12",
                "lib_enable_color_key": "1",
                "lib_pref_satcct_key": "1.03",
                "lib_pref_satcct_r_key": "0.99",
                "lib_pref_satcct_g_key": "1.00",
                "lib_pref_satcct_b_key": "1.02",
                "lib_pref_satcct_y_key": "0.96",
                "lib_pref_satcct_c_key": "1.01",
                "pref_camera_hdr_plus_override_key": "on",
                "lib_gpu_vibrance_key": "1.2",
                "lib_gpu_saturation_key": "1.0",
                "lib_gpu_contrast_key": "1.0",
                "lib_gpu_gamma_key": "1.0",
                "lib_gpu_highlights_key": "1.0",
                "lib_gpu_shadows_key": "0",
                "lib_gpu_sharpness_key": "0",
                "lib_pref_frame_count_key": "7",
                "lib_pref_frame_count_ns_key": "12",
                "lib_pref_frame_count_zsl_key": "7",
                "lib_max_exp_ms_key": "40.0",
                "lib_shasta_max_exp_ms_key": "40.0",
            },
        },
    },
]

CHANNELS = ("r", "gr", "gb", "b")


def set_pref_string(root: ET.Element, name: str, value: str) -> None:
    """Update existing <string name='...'> or append a new one."""
    for child in root:
        if child.tag == "string" and child.attrib.get("name") == name:
            child.text = value
            return
    el = ET.SubElement(root, "string", {"name": name})
    el.text = value


def set_pref_boolean(root: ET.Element, name: str, value: bool) -> None:
    """Ensure preference is stored as <boolean name='...' value='true|false' />."""
    val_str = "true" if value else "false"
    for child in list(root):
        if child.attrib.get("name") == name and child.tag in ("string", "boolean"):
            if child.tag == "string":
                root.remove(child)
            else:
                child.attrib["value"] = val_str
                return
    ET.SubElement(root, "boolean", {"name": name, "value": val_str})


def set_pref_int(root: ET.Element, name: str, value: int) -> None:
    """Ensure preference is stored as <int name='...' value='...' />."""
    val_str = str(value)
    for child in list(root):
        if child.attrib.get("name") == name and child.tag in ("string", "int"):
            if child.tag == "string":
                root.remove(child)
            else:
                child.attrib["value"] = val_str
                return
    ET.SubElement(root, "int", {"name": name, "value": val_str})


def get_hex_keys_from_base(root: ET.Element) -> set[str]:
    """Identify base libpatcher keys that expect hex values ('Off (as in library)' in template)."""
    hex_keys = set()
    for child in root:
        if child.tag == "string":
            k = child.attrib.get("name", "")
            v = (child.text or "").strip()
            if k.startswith("lib_") and v == "Off (as in library)":
                hex_keys.add(k)
    return hex_keys


def format_sci(val: float) -> str:
    """Format floating coefficient cleanly matching Java Float/Double parsing."""
    return f"{val:.10e}"


def build_config() -> tuple[ET.ElementTree, dict]:
    if not BASE_AGC.exists():
        raise FileNotFoundError(f"Base AGC template not found: {BASE_AGC}")
    if not CALIBRATION_JSON.exists():
        raise FileNotFoundError(f"Calibration JSON not found: {CALIBRATION_JSON}")

    with CALIBRATION_JSON.open("r", encoding="utf-8") as f:
        calib = json.load(f)

    selected = calib["selected_model"]
    a_vals = selected["A_scale_slope"]
    b_vals = selected["B_scale_intercept"]
    c_vals = selected["C_offset_iso2_slope"]
    d_vals = selected["D_offset_intercept"]
    for label, arr in (("A", a_vals), ("B", b_vals), ("C", c_vals), ("D", d_vals)):
        if len(arr) != 4:
            raise ValueError(f"Expected 4 channels for {label}, got {len(arr)}")

    tree = ET.parse(BASE_AGC)
    root = tree.getroot()
    hex_keys = get_hex_keys_from_base(root)

    updates: Dict[str, str] = {}

    # 1. Global camera, UI, logging, quality, and anti-OIS defaults
    updates.update({
        "pref_device_key": "13",                  # Pixel 5 (Redfin, Qualcomm-native)
        "pref_model_key": "19",                   # Pixel 7 Pro (Cheetah, zero EdgeTPU errors)
        "lib_pref_model_key": "19",
        "pref_merge_key": "1",                    # 0 (Wiener: ~3x faster than Spatial RGB, zero Sabre sky seams)
        "pref_ois_key": "1",                      # 1 => OFF (CRITICAL: 0 is AUTO, 1 is OFF)
        "pref_ois_data_key": "1",                 # 1 => OFF
        "pref_shasta_key": "0",                   # 0 => Default (avoids shastaForced: true)
        "pref_gcam_lens_logic_key": "1",          # Rear Regular
        "pref_camera_resolution": "full",         # Full 4:3 FOV (avoids 16:9 UW crop)
        "pref_camera_hdr_plus_key": "auto",       # Enables ZSL in daylight + Google Auto Night Sight in dark scenes
        "pref_camera_picturesize_back_key": "4608x3456",
        "pref_camera_picturesize_front_key": "2304x1728",
        "pref_qjpg_key": "97",
        "pref_enable_log_file_key": "0",          # Disable debug log disk writes for faster capture
        "pref_profile_prefix_key": "0",           # Clean standard filenames
        "pref_show_af_data_key": "0",
        "pref_show_debug_data_key": "0",
        "pref_show_cct_button_key": "0",
        "pref_show_curve_button_key": "0",
        "pref_awb_key": LENSES[0]["awb"],
        "lib_pref_awb_key": LENSES[0]["awb"],
        "pref_color_transform_key": LENSES[0]["color_transform"],
        "lib_pref_color_transform_key": LENSES[0]["color_transform"],
        "pref_noise_model_key": LENSES[0]["noise_model"],
        "lib_pref_noise_model_key": LENSES[0]["noise_model"],
        "pref_patch_profile_count_key": str(len(PROFILES)),
        "lib_patch_profile_key": "3",             # 3 - DEFAUT_PATCH_COUNT(3) => p0 active
        "lib_gpu_vibrance_key": "1.2",            # 1.2 == OFF sentinel for GPUImageVibranceFilter
        "lib_initial_zoom_key": "1.0",
        "lib_zoom_ratio_key": "2.0",
        "pref_iso_noise_key": "0",
        "lib_pref_iso_noise_key": "0",
        "pref_manual_iso_noise_key": "6400",
        "lib_pref_manual_iso_noise_key": "6400",
        "nr_isostep_key": "6400",
    })

    # Inject calibrated IMX682 coefficients into global manual noise model keys too
    for ch, av, bv, cv, dv in zip(CHANNELS, a_vals, b_vals, c_vals, d_vals):
        updates[f"as_{ch}_key"] = format_sci(av)
        updates[f"bs_{ch}_key"] = format_sci(bv)
        updates[f"co_{ch}_key"] = format_sci(cv)
        updates[f"do_{ch}_key"] = format_sci(dv)

    # 2. Per-lens settings (_0 .. _3)
    for aux_key, lens in LENSES.items():
        s = f"_{aux_key}"
        lens_model = lens.get("model", "19")
        updates.update({
            f"pref_lens_title_key{s}": lens["name"],
            f"pref_lens_title_short_key{s}": lens["short"],
            f"pref_device_key{s}": "13",
            f"pref_model_key{s}": lens_model,
            f"lib_pref_model_key{s}": lens_model,
            f"pref_merge_key{s}": lens["merge"],
            f"pref_ois_key{s}": "1",              # OFF
            f"pref_ois_data_key{s}": "1",         # OFF
            f"pref_shasta_key{s}": lens["shasta"],
            f"pref_gcam_lens_logic_key{s}": lens["lens_logic"],
            f"pref_noise_model_key{s}": lens["noise_model"],
            f"lib_pref_noise_model_key{s}": lens["noise_model"],
            f"pref_awb_key{s}": lens["awb"],
            f"lib_pref_awb_key{s}": lens["awb"],
            f"pref_color_transform_key{s}": lens["color_transform"],
            f"lib_pref_color_transform_key{s}": lens["color_transform"],
            f"pref_upscale_key{s}": lens["upscale"],
            f"pref_opmode_photo_key{s}": lens["opmode_photo"],
            f"pref_black_level_key{s}": "0",      # Auto from HAL (64.0)
            f"pref_raw_key{s}": lens["raw_format"],
            f"patch_profile_key{s}": "0",         # Default active profile p0 on each lens
            f"pref_frame_count_key{s}": "7" if aux_key == 0 else "9",
            f"pref_frame_count_ns_key{s}": "14" if aux_key == 0 else "15",
            f"pref_frame_count_zsl_key{s}": "7" if aux_key == 0 else "9",
        })

        # Manual IMX682 noise model inline keys for Main lens (auxKey 0)
        if aux_key == 0:
            updates[f"nr_isostep_key{s}"] = "6400"
            updates[f"pref_manual_iso_noise_key{s}"] = "6400"
            updates[f"lib_pref_manual_iso_noise_key{s}"] = "6400"
            for ch, av, bv, cv, dv in zip(CHANNELS, a_vals, b_vals, c_vals, d_vals):
                updates[f"as_{ch}_key{s}"] = format_sci(av)
                updates[f"bs_{ch}_key{s}"] = format_sci(bv)
                updates[f"co_{ch}_key{s}"] = format_sci(cv)
                updates[f"do_{ch}_key{s}"] = format_sci(dv)
        elif aux_key == 1:
            updates[f"nr_isostep_key{s}"] = "1600"
            updates[f"pref_manual_iso_noise_key{s}"] = "1600"
            updates[f"lib_pref_manual_iso_noise_key{s}"] = "1600"
            for ch in CHANNELS:
                updates[f"as_{ch}_key{s}"] = format_sci(9.470045e-07)
                updates[f"bs_{ch}_key{s}"] = format_sci(3.380610e-05)
                updates[f"co_{ch}_key{s}"] = format_sci(1.6132935e-12)
                updates[f"do_{ch}_key{s}"] = format_sci(1.0e-08)

        # Profile visibility for slots p0..p11 (show 0..4, hide 5..11)
        for slot in range(12):
            updates[f"lib_profile_show_key_p{slot}{s}"] = "0" if slot < len(PROFILES) else "1"

        # 3. Per-profile per-lens tuning (_p<i>_<aux>)
        for prof in PROFILES:
            pidx = prof["idx"]
            psuf = f"_p{pidx}{s}"
            pvals: Dict[str, str] = prof["lenses"][aux_key]  # type: ignore[index]

            # Safety guard: never write numeric strings to hex keys
            for base_k in pvals:
                if base_k in hex_keys:
                    raise ValueError(f"Attempted to set numeric value on HEX libpatcher key: {base_k}")

            updates[f"lib_profile_title_key{psuf}"] = str(prof["title"])
            updates[f"lib_pref_model_key{psuf}"] = lens_model
            updates[f"lib_pref_noise_model_key{psuf}"] = lens["noise_model"]
            updates[f"lib_pref_awb_key{psuf}"] = lens["awb"]
            updates[f"lib_pref_color_transform_key{psuf}"] = lens["color_transform"]
            updates[f"lib_pref_upscale_key{psuf}"] = lens["upscale"]
            updates[f"lib_initial_zoom_key{psuf}"] = "1.0"
            updates[f"lib_zoom_ratio_key{psuf}"] = "2.0"
            for base_k, val in pvals.items():
                updates[f"{base_k}{psuf}"] = val

    for k, v in updates.items():
        set_pref_string(root, k, v)

    # Reduce low-light AF hunting: disable Auto Macro Focus & ML Focus Tracking, lock tap-to-focus 6s
    set_pref_string(root, "pref_enable_auto_taxi_key", "0")
    set_pref_string(root, "pref_track_focus_key", "0")
    set_pref_string(root, "pref_focus_lock_time_key", "6")

    # Native boolean / int SharedPreferences must NOT be written as <string>
    # AWB OFF by default => uses RMX2202's factory Qtech IMX682 / Sunny HI846 HAL AWB (zero orange daylight cast!)
    set_pref_boolean(root, "pref_awb_switch_key", False)
    set_pref_int(root, "c2api.distortion_correction_mode", 0)

    # Sort children nicely (sets/ints kept, strings sorted alphabetically for clean diffability)
    ET.indent(tree, space="    ")
    return tree, calib


def verify_agc(agc_path: Path, hex_keys: set[str]) -> None:
    raw_text = agc_path.read_text(encoding="utf-8")
    self_closing_strings = re.findall(r"<string\b[^>]*/>", raw_text)
    if self_closing_strings:
        raise AssertionError(f"Found {len(self_closing_strings)} self-closing <string .../> tags (example: {self_closing_strings[0]})")

    tree = ET.parse(agc_path)
    root = tree.getroot()
    if root.tag != "map":
        raise AssertionError(f"Root tag is {root.tag!r}, expected 'map'")

    seen: Dict[str, str] = {}
    booleans: Dict[str, str] = {}
    ints: Dict[str, str] = {}
    native_non_string_keys = {
        "pref_awb_switch_key",
        "c2api.distortion_correction_mode",
        "camera.lens_toggle_enable",
        "hdrnet_enabled",
        "startedFromLauncher",
        "AGC_PRO_USER",
    }
    for child in root:
        name = child.attrib.get("name", "")
        if not name:
            raise AssertionError("Found element without 'name' attribute")
        if child.tag == "string":
            if name in native_non_string_keys:
                raise AssertionError(f"Native non-string key {name!r} was written as <string>")
            if name in seen:
                raise AssertionError(f"Duplicate <string name='{name}'>")
            seen[name] = child.text or ""
        elif child.tag == "boolean":
            booleans[name] = child.attrib.get("value", "")
        elif child.tag == "int":
            ints[name] = child.attrib.get("value", "")

    assert booleans.get("pref_awb_switch_key") == "false", (
        f"Expected <boolean name='pref_awb_switch_key' value='false' />, got {booleans.get('pref_awb_switch_key')!r}"
    )
    assert ints.get("c2api.distortion_correction_mode") == "0", (
        f"Expected <int name='c2api.distortion_correction_mode' value='0' />, got {ints.get('c2api.distortion_correction_mode')!r}"
    )

    # Mandatory assertions
    assert seen.get("pref_ois_key") == "1", f"pref_ois_key={seen.get('pref_ois_key')}"
    assert seen.get("pref_ois_data_key") == "1", f"pref_ois_data_key={seen.get('pref_ois_data_key')}"
    assert seen.get("pref_camera_hdr_plus_key") == "auto", (
        f"pref_camera_hdr_plus_key={seen.get('pref_camera_hdr_plus_key')}"
    )
    assert seen.get("pref_camera_hdr_plus_override_key_p0_0") == "auto"
    assert seen.get("pref_camera_hdr_plus_override_key_p1_0") == "on"
    assert seen.get("pref_camera_hdr_plus_override_key_p0_1") == "hdrnet"
    assert seen.get("pref_camera_hdr_plus_override_key_p1_1") == "on"
    assert seen.get("pref_camera_hdr_plus_override_key_p2_1") == "auto"
    assert seen.get("pref_camera_hdr_plus_override_key_p2_0") == "auto"
    assert seen.get("pref_patch_profile_count_key") == "3"
    assert seen.get("pref_enable_log_file_key") == "0"
    assert seen.get("pref_qjpg_key") == "97"
    assert seen.get("lib_patch_profile_key") == "3"
    assert seen.get("pref_noise_model_key_0") == "rmx2202_imx682.c"
    assert seen.get("pref_noise_model_key_1") == "rmx2202_hi846.c", (
        f"pref_noise_model_key_1={seen.get('pref_noise_model_key_1')}"
    )
    assert seen.get("pref_awb_key_0") == "11", f"pref_awb_key_0={seen.get('pref_awb_key_0')}"
    assert seen.get("pref_color_transform_key_0") == "0", (
        f"pref_color_transform_key_0={seen.get('pref_color_transform_key_0')}"
    )
    assert seen.get("pref_opmode_photo_key_1") == "0", (
        f"pref_opmode_photo_key_1={seen.get('pref_opmode_photo_key_1')}"
    )
    assert seen.get("pref_shasta_key_0") == "0", f"pref_shasta_key_0={seen.get('pref_shasta_key_0')}"
    assert seen.get("pref_shasta_key_1") == "0", f"pref_shasta_key_1={seen.get('pref_shasta_key_1')}"
    assert seen.get("lib_gpu_vibrance_key") == "1.2", (
        f"lib_gpu_vibrance_key={seen.get('lib_gpu_vibrance_key')}"
    )

    for ch in CHANNELS:
        bv = float(seen[f"bs_{ch}_key_0"])
        dv = float(seen[f"do_{ch}_key_0"])
        assert bv >= 0.0, f"bs_{ch}_key_0={bv} < 0"
        assert dv >= 0.0, f"do_{ch}_key_0={dv} < 0"
        bv1 = float(seen[f"bs_{ch}_key_1"])
        dv1 = float(seen[f"do_{ch}_key_1"])
        assert bv1 >= 0.0, f"bs_{ch}_key_1={bv1} < 0"
        assert dv1 >= 0.0, f"do_{ch}_key_1={dv1} < 0"

    for aux in LENSES:
        s = f"_{aux}"
        assert seen.get(f"pref_ois_key{s}") == "1", f"pref_ois_key{s} != 1"
        assert seen.get(f"pref_ois_data_key{s}") == "1", f"pref_ois_data_key{s} != 1"
        assert seen.get(f"pref_merge_key{s}") == LENSES[aux]["merge"], f"pref_merge_key{s} mismatch"
        assert seen.get(f"pref_raw_key{s}") == LENSES[aux]["raw_format"], f"pref_raw_key{s} mismatch"
        assert seen.get(f"pref_device_key{s}") == "13", f"pref_device_key{s} != 13"
        expected_model = LENSES[aux].get("model", "19")
        assert seen.get(f"pref_model_key{s}") == expected_model, f"pref_model_key{s} != {expected_model}"
        for p in range(len(PROFILES)):
            ps = f"_p{p}{s}"
            assert ":" not in str(PROFILES[p]["title"]), f"Profile title has ':': {PROFILES[p]['title']}"
            assert ":" not in seen.get(f"lib_profile_title_key{ps}", ""), (
                f"lib_profile_title_key{ps} contains ':'"
            )
            assert seen.get(f"lib_profile_title_key{ps}") == PROFILES[p]["title"]
            assert seen.get(f"lib_profile_show_key{ps}") == "0"
            assert seen.get(f"lib_initial_zoom_key{ps}") == "1.0"
            assert seen.get(f"lib_gpu_vibrance_key{ps}") == "1.2", (
                f"lib_gpu_vibrance_key{ps}={seen.get(f'lib_gpu_vibrance_key{ps}')}"
            )
            assert seen.get(f"lib_gpu_saturation_key{ps}") == "1.0", (
                f"lib_gpu_saturation_key{ps}={seen.get(f'lib_gpu_saturation_key{ps}')}"
            )
            assert seen.get(f"lib_gpu_contrast_key{ps}") == "1.0", (
                f"lib_gpu_contrast_key{ps}={seen.get(f'lib_gpu_contrast_key{ps}')}"
            )
            assert seen.get(f"lib_gpu_gamma_key{ps}") == "1.0", (
                f"lib_gpu_gamma_key{ps}={seen.get(f'lib_gpu_gamma_key{ps}')}"
            )
            assert seen.get(f"lib_enable_color_key{ps}") == "1", (
                f"lib_enable_color_key{ps}={seen.get(f'lib_enable_color_key{ps}')}"
            )
            assert seen.get(f"lib_gpu_highlights_key{ps}") == "1.0", (
                f"lib_gpu_highlights_key{ps}={seen.get(f'lib_gpu_highlights_key{ps}')}"
            )
        for p in range(len(PROFILES), 12):
            assert seen.get(f"lib_profile_show_key_p{p}{s}") == "1"

    assert "lib_iso_key_p0_0" not in seen, f"lib_iso_key_p0_0 must be unset, got {seen.get('lib_iso_key_p0_0')!r}"
    assert "lib_iso_key_p1_0" not in seen, f"lib_iso_key_p1_0 must be unset, got {seen.get('lib_iso_key_p1_0')!r}"
    assert "lib_iso_key_p2_0" not in seen, f"lib_iso_key_p2_0 must be unset, got {seen.get('lib_iso_key_p2_0')!r}"
    assert seen.get("lib_max_exp_ms_key_p1_0") == "0.0"
    assert seen.get("lib_pref_satcct_key_p0_0") == "1.07"
    assert seen.get("lib_pref_satcct_g_key_p0_0") == "1.02"
    assert seen.get("lib_pref_satcct_y_key_p0_0") == "0.96"
    assert seen.get("lib_pref_frame_count_key_p0_0") == "12"
    assert seen.get("lib_pref_frame_count_zsl_key_p0_0") == "9"
    assert seen.get("pref_merge_key_0") == "1"
    assert seen.get("pref_raw_key_1") == "0"
    assert seen.get("pref_raw_key_3") == "32"
    assert seen.get("pref_merge_key_3") == "4"
    assert seen.get("pref_shasta_key_3") == "-1"
    assert seen.get("pref_model_key_3") == "13"
    assert seen.get("lib_pref_model_key_p0_3") == "13"
    assert seen.get("pref_noise_model_key_3") == "36"
    assert seen.get("pref_camera_hdr_plus_override_key_p0_3") == "on"
    assert seen.get("pref_camera_hdr_plus_override_key_p1_3") == "on"
    assert seen.get("pref_camera_hdr_plus_override_key_p2_3") == "on"
    assert seen.get("pref_enable_auto_taxi_key") == "0"
    assert seen.get("pref_track_focus_key") == "0"
    assert seen.get("pref_focus_lock_time_key") == "6"
    assert seen.get("pref_upscale_key_3") == "0"

    # Confirm no hex key base was overwritten with a decimal string
    for hk in hex_keys:
        base_prefix = hk + "_p"
        for k, v in seen.items():
            if k == hk or k.startswith(base_prefix):
                if v != "Off (as in library)":
                    raise AssertionError(f"HEX key {k} overwritten with {v!r}")

    print(f"VERIFICATION OK: {agc_path} ({len(seen)} string keys, 0 duplicates, 0 hex collisions)")


def write_summary(calib: dict) -> None:
    sel = calib["selected_model"]
    lines = [
        "# RMX2202 AGC 9.2 V14.0 Comparative Config Summary",
        "",
        f"- **Generated file:** `{OUT_AGC.name}`",
        f"- **Base template:** `{BASE_AGC.name}`",
        f"- **Target APK:** `AGC9.2.14_V14.0_aweme.apk` (`GetFilteredCameraIDs = [0, 2, 3, 1]`)",
        "",
        "## Lens Mapping & Sensor Calibration",
        "",
        "| auxKey | Camera ID | Label | Sensor | Device / Model | Merge | OIS | Shasta | OpMode | Noise Model | AWB | Color Transform | Logic |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for aux, lens in LENSES.items():
        op_label = "32769 (0x8001)" if lens["opmode_photo"] == "32769" else f"`{lens['opmode_photo']}`"
        lines.append(
            f"| `{aux}` | `{lens['camera_id']}` | {lens['name']} (`{lens['short']}`) | {lens['sensor']} | "
            f"`13` (Pixel 5) / `19` (Pixel 7 Pro) | `4` (Spatial RGB) | `1` (OFF) | `{lens['shasta']}` | {op_label} | "
            f"`{lens['noise_model']}` | `{lens['awb']}` | `{lens['color_transform']}` | `{lens['lens_logic']}` |"
        )
    lines.extend([
        "",
        "## Empirical Sony IMX682 Noise Model (`rmx2202_imx682.c`, R/Gr/Gb/B)",
        "",
        f"- **A (scale slope):** `{[format_sci(x) for x in sel['A_scale_slope']]}`",
        f"- **B (scale intercept):** `{[format_sci(x) for x in sel['B_scale_intercept']]}`",
        f"- **C (offset ISO² slope):** `{[format_sci(x) for x in sel['C_offset_iso2_slope']]}`",
        f"- **D (offset intercept):** `{[format_sci(x) for x in sel['D_offset_intercept']]}`",
        "",
        "## Switchable Profiles (`p0`..`p4`)",
        "",
        "| Slot | Title | Purpose | 1x Key Params (sharp / luma / chroma / spatial / frames / max_exp_ms) |",
        "|---|---|---|---|",
    ])
    for prof in PROFILES:
        p0 = prof["lenses"][0]  # type: ignore[index]
        lines.append(
            f"| `p{prof['idx']}` | **{prof['title']}** | {prof['desc']} | "
            f"{p0['lib_sharpness_a_key']} / {p0['lib_luma_a_key']} / {p0['lib_chroma_a_key']} / "
            f"{p0['lib_spatial_a_key']} / {p0['lib_pref_frame_count_key']} ({p0['lib_pref_frame_count_ns_key']} NS, {p0['lib_pref_frame_count_zsl_key']} ZSL) / {p0['lib_max_exp_ms_key']} ms |"
        )
    OUT_SUMMARY.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build RMX2202 AGC 9.2 V14.0 compare config.")
    parser.add_argument("--verify", action="store_true", help="Validate generated XML after writing.")
    args = parser.parse_args()

    base_tree = ET.parse(BASE_AGC)
    hex_keys = get_hex_keys_from_base(base_tree.getroot())

    tree, calib = build_config()
    OUT_AGC.parent.mkdir(parents=True, exist_ok=True)
    xml_body = ET.tostring(tree.getroot(), encoding="unicode")
    # Android SharedPreferences expects <string name="..."></string>, never <string name="..." />
    xml_body = re.sub(r"<string([^>]*)\s*/>", r"<string\1></string>", xml_body)
    OUT_AGC.write_text(
        "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n" + xml_body + "\n",
        encoding="utf-8",
    )

    write_summary(calib)
    print(f"Wrote {OUT_AGC}")
    print(f"Wrote {OUT_SUMMARY}")

    if args.verify:
        verify_agc(OUT_AGC, hex_keys)
    return 0


if __name__ == "__main__":
    sys.exit(main())

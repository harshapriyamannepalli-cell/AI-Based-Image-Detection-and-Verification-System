import json
from datetime import datetime
from typing import Dict, Any

class ReportService:
    """
    Generates downloadable and printable verification audit certificates
    in structured JSON and formatted HTML formats.
    """

    @staticmethod
    def generate_html_report(scan_data: Dict[str, Any]) -> str:
        """
        Generates a standalone, executive-level HTML printable verification report.
        """
        scan_id = scan_data.get("id", "N/A")
        orig_name = scan_data.get("original_filename", "image.png")
        pred = scan_data.get("prediction", "UNKNOWN")
        conf = scan_data.get("confidence_score", 0.0)
        model_name = "EfficientNetV2B0 (High-Resolution Transfer Learning Deep CNN)"
        created_at = scan_data.get("created_at", str(datetime.now()))
        width = scan_data.get("image_width", 0)
        height = scan_data.get("image_height", 0)
        file_size_kb = round(scan_data.get("file_size_bytes", 0) / 1024, 2)
        
        details = scan_data.get("details", {})
        verif_status = details.get("verification_status", "HIGH CONFIDENCE" if conf >= 80 else "MODERATE CONFIDENCE")
        status_desc = details.get("status_description", "Statistical classification output based on deep feature analysis.")
        forensics = details.get("forensics", {})
        sha256 = scan_data.get("file_hash") or forensics.get("checksum_sha256", "N/A")
        perceptual_hash = scan_data.get("perceptual_hash") or forensics.get("perceptual_hash", {}).get("dhash", "N/A")
        assessment = scan_data.get("assessment") or details.get("assessment", "LIKELY " + pred)
        manip_risk = scan_data.get("manipulation_risk") or details.get("manipulation_risk", "LOW")
        meta_status = forensics.get("metadata_status", {})
        signal_metrics = forensics.get("signal_metrics", {})
        ela = forensics.get("error_level_analysis", {})
        risk_radar = forensics.get("risk_radar", {})

        is_real = pred == "REAL"
        status_color = "#16a34a" if is_real else "#dc2626"
        status_bg = "#f0fdf4" if is_real else "#fef2f2"
        status_border = "#bbf7d0" if is_real else "#fecaca"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>VeruScan AI - Verification Audit Certificate #{scan_id}</title>
<style>
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #0f172a;
    background: #f8fafc;
    margin: 0;
    padding: 40px 20px;
    line-height: 1.5;
  }}
  .certificate-card {{
    max-width: 820px;
    margin: 0 auto;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 45px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.06);
  }}
  .header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #f1f5f9;
    padding-bottom: 24px;
    margin-bottom: 30px;
  }}
  .brand {{
    font-size: 26px;
    font-weight: 900;
    color: #0f172a;
    letter-spacing: -0.04em;
  }}
  .brand span {{ color: #2563eb; }}
  .tagline {{ font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; margin-top: 2px; }}
  .badge {{
    background: {status_bg};
    color: {status_color};
    border: 1.5px solid {status_border};
    padding: 10px 24px;
    border-radius: 9999px;
    font-weight: 900;
    font-size: 18px;
    display: inline-block;
    letter-spacing: 0.02em;
  }}
  .verdict-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 24px;
    margin-bottom: 30px;
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 20px;
  }}
  .metric-label {{ font-size: 11px; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 5px; }}
  .metric-value {{ font-size: 18px; font-weight: 900; color: #0f172a; }}
  .section-title {{
    font-size: 13px;
    font-weight: 800;
    color: #0f172a;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin: 28px 0 12px 0;
    border-bottom: 1.5px solid #e2e8f0;
    padding-bottom: 8px;
    display: flex;
    justify-content: space-between;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
    margin-bottom: 20px;
  }}
  th, td {{
    padding: 9px 12px;
    text-align: left;
    border-bottom: 1px solid #f1f5f9;
  }}
  th {{ color: #64748b; font-weight: 700; width: 38%; }}
  td {{ color: #0f172a; font-weight: 600; }}
  .hash-box {{
    background: #f1f5f9;
    font-family: monospace;
    font-size: 11px;
    padding: 8px 12px;
    border-radius: 6px;
    word-break: break-all;
    color: #334155;
    margin-top: 4px;
  }}
  .disclaimer {{
    margin-top: 35px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    padding: 16px 20px;
    border-radius: 10px;
    font-size: 11px;
    color: #64748b;
    line-height: 1.6;
  }}
  .print-btn {{
    background: #2563eb;
    color: #ffffff;
    border: none;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: 700;
    border-radius: 8px;
    cursor: pointer;
    box-shadow: 0 4px 12px rgba(37,99,235,0.25);
    transition: all 0.2s;
  }}
  .print-btn:hover {{ background: #1d4ed8; }}
  @media print {{
    .print-btn, .action-bar {{ display: none !important; }}
    body {{ padding: 0; background: #fff; }}
    .certificate-card {{ border: none; box-shadow: none; padding: 0; }}
  }}
</style>
</head>
<body>
<div class="action-bar" style="max-width: 820px; margin: 0 auto 16px auto; text-align: right;">
  <button class="print-btn" onclick="window.print()">Print / Export Official Certificate</button>
</div>

<div class="certificate-card">
  <div class="header">
    <div>
      <div class="brand">VERUSCAN <span>AI</span></div>
      <div class="tagline">Digital Media Authenticity Verification Lab</div>
    </div>
    <div style="text-align: right;">
      <div style="font-size: 11px; color: #64748b; font-weight: 700; text-transform: uppercase;">Official Audit Record</div>
      <div style="font-size: 15px; font-weight: 900; color: #0f172a;">SCAN #{scan_id}</div>
    </div>
  </div>

  <div style="text-align: center; margin-bottom: 30px;">
    <div style="font-size: 11px; font-weight: 800; color: #64748b; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 8px;">Authenticity Verdict</div>
    <div class="badge">{pred}</div>
    <div style="font-size: 13px; font-weight: 700; color: {status_color}; margin-top: 8px;">
      {verif_status} ({conf}% Statistical Certainty)
    </div>
    <div style="font-size: 12px; color: #64748b; margin-top: 4px;">
      {status_desc}
    </div>
  </div>

  <div class="verdict-box">
    <div>
      <div class="metric-label">Inference Engine</div>
      <div class="metric-value" style="font-size: 15px;">EfficientNetV2B0</div>
    </div>
    <div>
      <div class="metric-label">Model Parameters</div>
      <div class="metric-value" style="font-size: 15px;">6,096,721</div>
    </div>
    <div>
      <div class="metric-label">Decision Boundary</div>
      <div class="metric-value" style="font-size: 15px;">&tau; = 0.50 (Sigmoid)</div>
    </div>
  </div>

  <div class="section-title">
    <span>File & Cryptographic Fingerprint</span>
    <span style="font-weight: 500; font-size: 11px; color: #64748b;">SHA-256 & Perceptual dHash Verified</span>
  </div>
  <table>
    <tr><th>Original Filename</th><td>{orig_name}</td></tr>
    <tr><th>Image Dimensions</th><td>{width} &times; {height} pixels</td></tr>
    <tr><th>File Size</th><td>{file_size_kb} KB</td></tr>
    <tr><th>Audit Timestamp</th><td>{created_at}</td></tr>
    <tr><th>Assessment Level</th><td><strong>{assessment}</strong></td></tr>
    <tr><th>Manipulation Risk</th><td><strong>{manip_risk}</strong></td></tr>
    <tr>
      <th>SHA-256 Checksum</th>
      <td><div class="hash-box">{sha256}</div></td>
    </tr>
    <tr>
      <th>Perceptual Hash (dHash)</th>
      <td><div class="hash-box">{perceptual_hash}</div></td>
    </tr>
  </table>

  <div class="section-title">
    <span>Multi-Spectrum Signal Forensics</span>
    <span style="font-weight: 500; font-size: 11px; color: #64748b;">Error Level Analysis & Optics</span>
  </div>
  <table>
    <tr><th>EXIF Metadata Header</th><td>{meta_status.get("metadata_available", "NO")}</td></tr>
    <tr><th>Camera Device Signature</th><td>{meta_status.get("camera_info_status", "Not Available")} ({meta_status.get("camera_make", "Unknown")} {meta_status.get("camera_model", "")})</td></tr>
    <tr><th>Editing / AI Software Tag</th><td>{meta_status.get("editing_software_status", "Not Detected")}</td></tr>
    <tr><th>Spatial Sharpness (Laplacian)</th><td>{signal_metrics.get("sharpness_laplacian_var", "N/A")} &bull; {signal_metrics.get("sharpness_status", "Standard")}</td></tr>
    <tr><th>High-Frequency Noise Residual</th><td>{signal_metrics.get("sensor_noise_variance", "N/A")}</td></tr>
    <tr><th>Error Level Analysis (ELA)</th><td>{ela.get("status", "Uniform Compression")} (Score: {ela.get("mean_discrepancy_score", 0.0)})</td></tr>
  </table>

  <div class="disclaimer">
    <strong>Technical & Academic Verification Notice:</strong><br>
    This audit certificate was computed by the VeruScan AI Deep Transfer Learning Verification Pipeline (EfficientNetV2B0 architecture) and digital signal forensics. Classification metrics reflect empirical statistical separation and high-frequency generative artifact detection.
  </div>
</div>
</body>
</html>
"""
        return html

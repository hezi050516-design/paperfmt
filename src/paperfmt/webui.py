"""PaperFormat Web UI - browser-based interface for paperfmt."""

import os
import json
import tempfile
from pathlib import Path
from flask import Flask, render_template_string, request, jsonify, send_file

from .executor import apply_rules
from .template_analyzer import extract_styles
from .standards import get_standard, list_standards
from .rule_engine import merge_rules
from .models import Source

app = Flask(__name__)

HTML = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PaperFormat</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f5f5f5;min-height:100vh;display:flex;justify-content:center;padding:40px 16px}
.card{background:#fff;border-radius:12px;box-shadow:0 2px 12px rgba(0,0,0,.08);max-width:560px;width:100%;padding:32px}
h1{font-size:24px;margin-bottom:4px}
.sub{color:#888;font-size:14px;margin-bottom:24px}
.form-group{margin-bottom:20px}
label{display:block;font-size:14px;font-weight:600;margin-bottom:6px;color:#333}
input[type=file],select,input[type=text]{width:100%;padding:10px 12px;border:1px solid #ddd;border-radius:8px;font-size:14px}
select{background:#fff}
.hint{font-size:12px;color:#999;margin-top:4px}
.checkbox-row{display:flex;align-items:center;gap:8px}
.checkbox-row input{width:auto}
.btn{width:100%;padding:12px;background:#1a73e8;color:#fff;border:none;border-radius:8px;font-size:16px;font-weight:600;cursor:pointer;margin-top:8px}
.btn:hover{background:#1557b0}
.btn:disabled{opacity:.6;cursor:not-allowed}
.output{margin-top:24px;padding:16px;background:#f0f9f0;border-radius:8px;display:none}
.output.error{background:#fff0f0}
.output pre{font-size:13px;white-space:pre-wrap;word-break:break-all;margin-top:8px}
.dl-btn{display:inline-block;margin-top:12px;padding:8px 20px;background:#34a853;color:#fff;border-radius:6px;text-decoration:none;font-size:14px}
</style>
</head>
<body>
<div class="card">
  <h1>PaperFormat</h1>
  <div class="sub">论文格式智能体 - 上传即格式化</div>
  <form id="fm">
    <div class="form-group">
      <label>目标论文 (.docx)</label>
      <input type="file" name="target" accept=".docx" required>
    </div>
    <div class="form-group">
      <label>格式模板 .docx (可选)</label>
      <input type="file" name="template" accept=".docx">
      <div class="hint">上传参考模板，自动提取格式规则并应用</div>
    </div>
    <div class="form-group">
      <label>内置标准</label>
      <select name="standard">
        <option value="">不使用</option>
        {% for s in standards %}
        <option value="{{s}}">{{s}}</option>
        {% endfor %}
      </select>
    </div>
    <div class="form-group">
      <label>DeepSeek API Key (可选)</label>
      <input type="text" name="api_key" placeholder="sk-...">
      <div class="hint">用于 LLM 识别标题结构、图表标注等</div>
    </div>
    <div class="form-group">
      <div class="checkbox-row">
        <input type="checkbox" name="clean" id="clean">
        <label for="clean">清理空段落</label>
      </div>
    </div>
    <button type="submit" class="btn" id="submit">开始格式化</button>
  </form>
  <div class="output" id="out"></div>
</div>
<script>
document.getElementById('fm').onsubmit = async e => {
  e.preventDefault();
  const btn = document.getElementById('submit');
  btn.disabled = true;
  btn.textContent = '处理中...';
  const out = document.getElementById('out');
  out.style.display = 'none';
  const fd = new FormData(e.target);
  try {
    const r = await fetch('/format', {method:'POST',body:fd});
    const data = await r.json();
    out.className = 'output' + (data.success ? '' : ' error');
    out.innerHTML = '<strong>' + (data.success ? '格式化成功' : '出错了') + '</strong><pre>' +
      JSON.stringify(data, null, 2) + '</pre>';
    if (data.download_url) {
      out.innerHTML += '<a class="dl-btn" href="' + data.download_url + '" download>下载格式化文档</a>';
    }
    out.style.display = 'block';
  } catch(err) {
    out.className = 'output error';
    out.innerHTML = '<strong>请求失败</strong><pre>' + err.message + '</pre>';
    out.style.display = 'block';
  }
  btn.disabled = false;
  btn.textContent = '开始格式化';
};
</script>
</body>
</html>"""

OUTPUT_DIR = Path(tempfile.gettempdir()) / "paperfmt_outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@app.route("/")
def index():
    return render_template_string(HTML, standards=list_standards())


@app.route("/format", methods=["POST"])
def do_format():
    target_file = request.files.get("target")
    if not target_file or not target_file.filename.endswith(".docx"):
        return jsonify({"success": False, "error": "请上传 .docx 格式的目标文件"})

    template_file = request.files.get("template")
    standard_name = request.form.get("standard", "")
    api_key = request.form.get("api_key", "")
    clean_flag = request.form.get("clean") == "on"

    if api_key:
        os.environ["DEEPSEEK_API_KEY"] = api_key

    target_path = Path(tempfile.gettempdir()) / f"target_{os.getpid()}.docx"
    target_file.save(str(target_path))

    try:
        template_rules = None
        standard_rules = None

        if template_file and template_file.filename.endswith(".docx"):
            tpl_path = Path(tempfile.gettempdir()) / f"tpl_{os.getpid()}.docx"
            template_file.save(str(tpl_path))
            template_rules = extract_styles(str(tpl_path))

        if standard_name:
            try:
                standard_rules = get_standard(standard_name)
            except ValueError as e:
                return jsonify({"success": False, "error": str(e)})

        if template_rules and standard_rules:
            ruleset = merge_rules(template_rules, standard_rules)
        elif template_rules:
            ruleset = template_rules
        elif standard_rules:
            ruleset = standard_rules
        else:
            return jsonify({"success": False, "error": "请提供模板文件或选择内置标准"})

        output_path = OUTPUT_DIR / f"formatted_{os.getpid()}.docx"
        warnings = apply_rules(str(target_path), ruleset, str(output_path), api_key=api_key or None)

        llm_info = {}
        if api_key:
            llm_info["llm_enabled"] = True
            llm_info["llm_model"] = "deepseek-chat"

        result = {
            "success": len(warnings) == 0,
            "applied_rules": len(ruleset.rules),
            "warnings": warnings,
            "download_url": f"/download/{output_path.name}",
            **llm_info,
        }
        return jsonify(result)

    except Exception as e:
        return jsonify({"success": False, "error": str(e)})

    finally:
        if target_path.exists():
            target_path.unlink(missing_ok=True)


@app.route("/download/<filename>")
def download_file(filename):
    path = OUTPUT_DIR / filename
    if path.exists():
        return send_file(str(path), as_attachment=True, download_name="formatted.docx")
    return "文件不存在", 404


def run_web(host: str = "127.0.0.1", port: int = 7860, open_browser: bool = True):
    """Start the PaperFormat web UI."""
    if open_browser:
        import webbrowser
        url = f"http://{host}:{port}"
        try:
            webbrowser.open(url)
        except Exception:
            pass
    app.run(host=host, port=port, debug=False)

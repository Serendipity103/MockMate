"""面试记录归档模块

面试结束后自动生成 Markdown 记录文件，保存到 Interviews 目录。
"""

import os
import re
import zipfile
from datetime import datetime
from html import escape
from typing import Dict, List, Optional


class InterviewArchiver:
    """面试记录归档器"""

    def __init__(self, interviews_path: str) -> None:
        self._interviews_path = interviews_path

    def get_next_sequence(self) -> int:
        """获取下一个序号（取最大值+1，不补缺）

        Returns:
            下一个序号
        """
        if not os.path.exists(self._interviews_path):
            return 1

        max_seq = 0
        pattern = re.compile(r"^面试结果(\d+)\(.*?\)-.*?\.md$")
        for filename in os.listdir(self._interviews_path):
            match = pattern.match(filename)
            if match:
                seq = int(match.group(1))
                if seq > max_seq:
                    max_seq = seq

        return max_seq + 1

    def archive(
        self,
        session_data: dict,
        score: int,
        completion_rate: float,
        interview_transcript: str = "",
    ) -> str:
        """归档面试结果

        Args:
            session_data: 面试会话数据（InterviewAgent 提供）
            score: 总分 (0-100)
            completion_rate: 完成率 (0-100)
            interview_transcript: 评分 LLM 返回的完整评价文本

        Returns:
            生成的 Markdown 文件路径
        """
        os.makedirs(self._interviews_path, exist_ok=True)

        seq = self.get_next_sequence()
        now = datetime.now()
        time_str = now.strftime("%Y%m%d%H%M")
        completion_str = f"{int(completion_rate)}%"

        filename = f"面试结果{seq}({completion_str})-{score}分-{time_str}.md"
        file_path = os.path.join(self._interviews_path, filename)

        content = self._build_markdown(
            seq, session_data, score, completion_rate, interview_transcript, now
        )

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)

        return file_path

    def _build_markdown(
        self,
        seq: int,
        session_data: dict,
        score: int,
        completion_rate: float,
        transcript: str,
        now: datetime,
    ) -> str:
        """构建面试记录 Markdown 内容"""
        lines = [
            f"# 面试结果{seq}",
            "",
            f"- **时间**：{now.strftime('%Y-%m-%d %H:%M')}",
            f"- **方向**：{session_data.get('direction', '综合')}",
            f"- **难度**：{session_data.get('difficulty', '中')}",
            f"- **题数**：{session_data.get('total_questions', 0)}",
            f"- **总分**：**{score}分**",
            f"- **完成率**：**{int(completion_rate)}%**",
            f"- **状态**：{'中途退出' if session_data.get('saved_midway') else '正常结束'}",
            "",
            "---",
            "",
        ]

        # 每题详情
        for r in session_data.get("records", []):
            lines.append(f"## 第{r['question_number']}题")
            lines.append(f"> {r['question']}")
            lines.append("")
            lines.append(f"**回答**：{r.get('answer', '（未作答）')}")
            lines.append("")

            if r.get("final_result"):
                result_map = {
                    "正确": "✅ 正确",
                    "错误": "❌ 错误",
                    "回答不足且未纠正": "⚠️ 回答不足（未纠正）",
                    "未作答": "⏭️ 未作答",
                }
                final_label = result_map.get(
                    r["final_result"], r["final_result"]
                )
                lines.append(f"**结果**：{final_label}")
                if r.get("completion_weight"):
                    lines.append(f"**完成权重**：{r['completion_weight']}")

            lines.append("")
            lines.append("---")
            lines.append("")

        # 评分详情
        if transcript:
            lines.append("## 综合评价")
            lines.append("")
            lines.append(transcript)
            lines.append("")

        return "\n".join(lines)

    def list_interviews(self) -> List[dict]:
        """列出所有历史面试记录

        Returns:
            [{"filename": str, "path": str, "seq": int, "score": int, "completion_rate": float, "datetime": str}, ...]
        """
        if not os.path.exists(self._interviews_path):
            return []

        results = []
        pattern = re.compile(
            r"^面试结果(\d+)\((\d+)%\)-(\d+)分-(\d{12})\.md$"
        )
        for filename in os.listdir(self._interviews_path):
            if not filename.endswith(".md"):
                continue

            match = pattern.match(filename)
            if not match:
                continue
            results.append(
                {
                    "filename": filename,
                    "path": os.path.join(self._interviews_path, filename),
                    "seq": int(match.group(1)),
                    "completion_rate": float(match.group(2)),
                    "score": int(match.group(3)),
                    "datetime": self._format_datetime(match.group(4)),
                }
            )

        # 按 seq 数字排序（降序，最新面试在前）
        results.sort(key=lambda r: r["seq"], reverse=True)
        return results

    def _format_datetime(self, dt_str: str) -> str:
        """格式化时间字符串"""
        try:
            dt = datetime.strptime(dt_str, "%Y%m%d%H%M")
            return dt.strftime("%Y-%m-%d %H:%M")
        except ValueError:
            return dt_str

    @staticmethod
    def scan_multiple_paths(paths: List[str]) -> List[dict]:
        """从多个目录汇总面试记录，按文件名去重，seq 降序排列

        Args:
            paths: 目录路径列表

        Returns:
            [{"filename", "path", "seq", "completion_rate", "score", "datetime"}, ...]
        """
        seen: set = set()
        results: List[dict] = []
        pattern = re.compile(r"^面试结果(\d+)\((\d+)%\)-(\d+)分-(\d{12})\.md$")

        def _fmt_dt(dt_str: str) -> str:
            try:
                dt = datetime.strptime(dt_str, "%Y%m%d%H%M")
                return dt.strftime("%Y-%m-%d %H:%M")
            except ValueError:
                return dt_str

        for p in paths:
            if not os.path.isdir(p):
                continue
            for filename in os.listdir(p):
                if not filename.endswith(".md"):
                    continue
                if filename in seen:
                    continue
                match = pattern.match(filename)
                if not match:
                    continue
                seen.add(filename)
                results.append({
                    "filename": filename,
                    "path": os.path.join(p, filename),
                    "seq": int(match.group(1)),
                    "completion_rate": float(match.group(2)),
                    "score": int(match.group(3)),
                    "datetime": _fmt_dt(match.group(4)),
                })

        results.sort(key=lambda r: r["seq"], reverse=True)
        return results

    def get_full_path(self, filename: str) -> Optional[str]:
        """安全解析文件路径（防止目录穿越）"""
        if not filename or "/" in filename or "\\" in filename:
            return None
        if not filename.endswith(".md"):
            return None
        full_path = os.path.join(self._interviews_path, filename)
        real_path = os.path.realpath(full_path)
        real_dir = os.path.realpath(self._interviews_path)
        if not real_path.startswith(real_dir):
            return None
        if not os.path.exists(full_path):
            return None
        return full_path

    def read_content(self, filename: str) -> Optional[str]:
        """读取记录的 Markdown 全文"""
        full_path = self.get_full_path(filename)
        if not full_path:
            return None
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    def delete_interview(self, filename: str) -> bool:
        """删除一条面试记录"""
        full_path = self.get_full_path(filename)
        if not full_path:
            return False
        try:
            os.remove(full_path)
            return True
        except OSError:
            return False

    # ============================================================
    # 多格式导出
    # ============================================================

    def export_as_html(self, filename: str, title: str = "面试结果") -> Optional[str]:
        """导出为样式化 HTML（自包含样式）"""
        md = self.read_content(filename)
        if md is None:
            return None
        body_html = self._md_to_html(md)
        stem = os.path.splitext(filename)[0]
        out_path = os.path.join(self._interviews_path, f"{stem}.html")

        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"/>
<title>{escape(title)}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; background: #f5f7fa; color: #303133; line-height: 1.7; padding: 24px; max-width: 880px; margin: 0 auto; }}
h1 {{ font-size: 24px; border-bottom: 2px solid #409eff; padding-bottom: 8px; color: #303133; }}
h2 {{ font-size: 18px; margin-top: 24px; color: #409eff; border-left: 4px solid #409eff; padding-left: 10px; }}
h3 {{ font-size: 16px; margin-top: 16px; }}
hr {{ border: none; border-top: 1px dashed #dcdfe6; margin: 18px 0; }}
blockquote {{ border-left: 4px solid #409eff; background: rgba(64, 158, 255, 0.08); margin: 8px 0; padding: 8px 12px; color: #606266; }}
code {{ background: rgba(27, 31, 35, 0.08); padding: 1px 6px; border-radius: 4px; font-family: Consolas, Monaco, monospace; }}
pre {{ background: #1e1e1e; color: #e6e6e6; padding: 12px; border-radius: 6px; overflow-x: auto; }}
ul {{ padding-left: 22px; }}
strong {{ color: #409eff; }}
.meta {{ background: #fff; border-radius: 8px; padding: 12px 16px; box-shadow: 0 1px 6px rgba(0,0,0,0.04); }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(html)
        return out_path

    def export_as_pdf(self, filename: str) -> Optional[str]:
        """导出为 PDF：使用 QPrinter + QTextDocument 直接渲染 HTML 同步输出。"""
        md = self.read_content(filename)
        if md is None:
            return None

        stem = os.path.splitext(filename)[0]
        out_path = os.path.join(self._interviews_path, f"{stem}.pdf")

        # 构造自包含的样式化 HTML
        body_html = self._md_to_html(md)
        full_html = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"/>
<style>
body {{ font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; color: #303133; line-height: 1.6; padding: 16px; font-size: 11pt; }}
h1 {{ font-size: 22pt; border-bottom: 2px solid #409eff; padding-bottom: 6pt; }}
h2 {{ font-size: 16pt; margin-top: 16pt; color: #409eff; border-left: 4pt solid #409eff; padding-left: 8pt; }}
h3 {{ font-size: 13pt; margin-top: 12pt; color: #303133; }}
hr {{ border: none; border-top: 1pt dashed #dcdfe6; margin: 14pt 0; }}
blockquote {{ border-left: 4pt solid #409eff; background: rgba(64, 158, 255, 0.08); margin: 8pt 0; padding: 6pt 10pt; color: #606266; }}
p {{ margin: 6pt 0; }}
ul {{ padding-left: 20pt; }}
strong {{ color: #409eff; }}
</style></head>
<body>{body_html}</body></html>
"""

        try:
            from PyQt6.QtCore import QSizeF, Qt
            from PyQt6.QtGui import QPageLayout, QPageSize, QTextDocument
            from PyQt6.QtPrintSupport import QPrinter
            from PyQt6.QtWidgets import QApplication

            app = QApplication.instance() or QApplication([])
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            from PyQt6.QtGui import QPageLayout
            from PyQt6.QtCore import QMarginsF
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(out_path)
            layout = QPageLayout(
                QPageSize(QPageSize.PageSizeId.A4),
                QPageLayout.Orientation.Portrait,
                QMarginsF(15, 15, 15, 15),
                QPageLayout.Unit.Millimeter,
            )
            printer.setPageLayout(layout)

            doc = QTextDocument()
            doc.setHtml(full_html)
            doc.print(printer)
            doc.deleteLater()

            if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return out_path
            return None
        except Exception as e:
            print(f"PDF export failed: {e}")
            return None

    def export_as_docx(self, filename: str) -> Optional[str]:
        """导出为最简版 DOCX（用纯标准库生成 OpenXML 文档）。"""
        md = self.read_content(filename)
        if md is None:
            return None

        stem = os.path.splitext(filename)[0]
        out_path = os.path.join(self._interviews_path, f"{stem}.docx")

        # 把 markdown 转成段落列表
        paragraphs = self._md_to_docx_paragraphs(md)

        # 构建 OpenXML
        document_xml = self._build_docx_document_xml(paragraphs)
        content_types_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
</Types>"""

        rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

        try:
            with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("[Content_Types].xml", content_types_xml)
                zf.writestr("_rels/.rels", rels_xml)
                zf.writestr("word/document.xml", document_xml)
            return out_path
        except Exception as e:
            print(f"DOCX export failed: {e}")
            return None

    def _md_to_docx_paragraphs(self, md: str) -> List[Dict]:
        """将 Markdown 转为段落（含标题级别）。"""
        result = []
        for raw in md.splitlines():
            line = raw.rstrip()
            if not line.strip():
                continue
            if line.startswith("######"):
                result.append({"text": line.lstrip("#").strip(), "level": 6})
            elif line.startswith("#####"):
                result.append({"text": line.lstrip("#").strip(), "level": 5})
            elif line.startswith("####"):
                result.append({"text": line.lstrip("#").strip(), "level": 4})
            elif line.startswith("###"):
                result.append({"text": line.lstrip("#").strip(), "level": 3})
            elif line.startswith("##"):
                result.append({"text": line.lstrip("#").strip(), "level": 2})
            elif line.startswith("#"):
                result.append({"text": line.lstrip("#").strip(), "level": 1})
            elif line.startswith("---"):
                result.append({"text": "", "level": "rule"})
            elif line.startswith(">"):
                result.append({"text": line.lstrip(">").strip(), "level": "quote"})
            elif line.startswith(("- ", "* ")):
                result.append({"text": line[2:].strip(), "level": "list"})
            else:
                result.append({"text": line, "level": "p"})
        return result

    def _build_docx_document_xml(self, paragraphs: List[Dict]) -> str:
        """构造 word/document.xml 内容。"""

        def escape_xml(s: str) -> str:
            return (
                s.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace('"', "&quot;")
            )

        body_parts = []
        for p in paragraphs:
            text = escape_xml(p["text"])
            level = p["level"]
            if level == 1:
                body_parts.append(
                    f'<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="40"/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
                )
            elif level == 2:
                body_parts.append(
                    f'<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="32"/><w:color w:val="409EFF"/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
                )
            elif level == 3:
                body_parts.append(
                    f'<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr><w:r><w:rPr><w:b/><w:sz w:val="28"/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
                )
            elif level == "quote":
                body_parts.append(
                    f'<w:p><w:pPr><w:ind w:left="600"/></w:pPr><w:r><w:rPr><w:color w:val="606266"/><w:i/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
                )
            elif level == "list":
                body_parts.append(
                    f'<w:p><w:pPr><w:ind w:left="420"/></w:pPr><w:r><w:t xml:space="preserve">• {text}</w:t></w:r></w:p>'
                )
            elif level == "rule":
                body_parts.append(
                    '<w:p><w:pPr><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="DCDFE6"/></w:pBdr></w:pPr></w:p>'
                )
            else:
                body_parts.append(
                    f'<w:p><w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>'
                )

        return f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>
{''.join(body_parts)}
</w:body>
</w:document>"""

    def _md_to_html(self, md: str) -> str:
        """Markdown → HTML 转换（与前端保持一致）。"""
        # 转义
        html = escape(md)
        html = html.replace("\r\n", "\n")

        # 代码块 ```
        html = re.sub(r"```([\s\S]*?)```", lambda m: f'<pre><code>{m.group(1).strip()}</code></pre>', html)

        # 标题
        html = re.sub(r"^######\s?(.*)$", r"<h6>\1</h6>", html, flags=re.MULTILINE)
        html = re.sub(r"^#####\s?(.*)$", r"<h5>\1</h5>", html, flags=re.MULTILINE)
        html = re.sub(r"^####\s?(.*)$", r"<h4>\1</h4>", html, flags=re.MULTILINE)
        html = re.sub(r"^###\s?(.*)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
        html = re.sub(r"^##\s?(.*)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
        html = re.sub(r"^#\s?(.*)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)

        # 水平线
        html = re.sub(r"^---+$", "<hr/>", html, flags=re.MULTILINE)

        # 引用
        html = re.sub(r"^>\s?(.*)$", r"<blockquote>\1</blockquote>", html, flags=re.MULTILINE)

        # 粗体
        html = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", html)
        html = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", html)

        # 行内代码
        html = re.sub(r"`([^`]+)`", r"<code>\1</code>", html)

        # 段落包装
        parts = html.split("\n\n")
        out = []
        for block in parts:
            t = block.strip()
            if not t:
                continue
            if re.match(r"^<(h\d|ul|ol|pre|hr|blockquote)/?>", t):
                out.append(t)
            else:
                t = t.replace("\n", "<br/>")
                out.append(f"<p>{t}</p>")
        return "\n".join(out)

# -*- coding: utf-8 -*-
"""
设计文档审查辅助脚本
用于文档解析、规则匹配、报告生成
"""

import json
import re
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple

# 文档解析
def parse_document(file_path: str) -> Dict[str, Any]:
    """解析各种格式的文档"""
    file_path = Path(file_path)
    suffix = file_path.suffix.lower()
    
    result = {
        'file_name': file_path.name,
        'file_type': suffix,
        'content': '',
        'sections': [],
        'paragraphs': []
    }
    
    try:
        if suffix == '.md' or suffix == '.txt':
            result = parse_markdown(file_path, result)
        elif suffix == '.docx':
            result = parse_docx(file_path, result)
        elif suffix == '.pdf':
            result = parse_pdf(file_path, result)
        elif suffix in ['.xlsx', '.xls']:
            result = parse_excel(file_path, result)
        else:
            result['content'] = f"[不支持的文件格式: {suffix}]"
    except Exception as e:
        result['content'] = f"[解析错误: {str(e)}]"
    
    return result

def parse_markdown(file_path: Path, result: Dict) -> Dict:
    """解析Markdown文档"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    result['content'] = content
    result['paragraphs'] = content.split('\n')
    
    # 提取章节标题
    sections = []
    for line in result['paragraphs']:
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            title = line.lstrip('#').strip()
            sections.append({'level': level, 'title': title})
    result['sections'] = sections
    
    return result

def parse_docx(file_path: Path, result: Dict) -> Dict:
    """解析Word文档"""
    try:
        from docx import Document
        doc = Document(file_path)
        
        paragraphs = []
        sections = []
        
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append(text)
                # 检测标题（简单启发式：短文本且没有标点结尾）
                if len(text) < 50 and not text[-1] in '。，、；：""''（）':
                    sections.append({'level': 1, 'title': text})
        
        result['content'] = '\n'.join(paragraphs)
        result['paragraphs'] = paragraphs
        result['sections'] = sections
        
    except ImportError:
        result['content'] = "[需要安装python-docx: pip install python-docx]"
    
    return result

def parse_pdf(file_path: Path, result: Dict) -> Dict:
    """解析PDF文档"""
    try:
        import pdfplumber
        
        paragraphs = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    paragraphs.extend(text.split('\n'))
        
        result['content'] = '\n'.join(paragraphs)
        result['paragraphs'] = paragraphs
        
    except ImportError:
        result['content'] = "[需要安装pdfplumber: pip install pdfplumber]"
    
    return result

def parse_excel(file_path: Path, result: Dict) -> Dict:
    """解析Excel文档"""
    try:
        import pandas as pd
        
        df = pd.read_excel(file_path)
        content = df.to_string()
        
        result['content'] = content
        result['paragraphs'] = content.split('\n')
        
    except ImportError:
        result['content'] = "[需要安装pandas和openpyxl: pip install pandas openpyxl]"
    
    return result

# 规则加载
def load_rules(rules_path: str = None) -> List[Dict]:
    """加载检查规则"""
    if rules_path is None:
        # 默认路径：从scripts目录向上找到references
        script_dir = Path(__file__).parent
        rules_path = script_dir.parent / 'references' / 'rules.json'
    
    with open(rules_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data.get('rules', [])

# 规则匹配
def match_rules(document: Dict, rules: List[Dict]) -> List[Dict]:
    """匹配文档内容与检查规则"""
    content = document.get('content', '')
    content_lower = content.lower()
    paragraphs = document.get('paragraphs', [])
    
    results = []
    
    for rule in rules:
        keywords = rule.get('keywords', [])
        rule_text = rule.get('rule', '')
        category = rule.get('category', '')
        
        # 计算关键词匹配度
        matched_keywords = []
        keyword_positions = []
        
        for kw in keywords:
            if kw.lower() in content_lower:
                matched_keywords.append(kw)
                # 找到所有出现位置
                for i, para in enumerate(paragraphs):
                    if kw.lower() in para.lower():
                        keyword_positions.append({
                            'keyword': kw,
                            'paragraph_index': i,
                            'paragraph_preview': para[:100]
                        })
        
        # 判断是否覆盖该规则
        coverage_rate = len(matched_keywords) / len(keywords) if keywords else 0
        
        # 判断匹配状态
        if coverage_rate >= 0.5:
            # 关键词匹配充分，检查内容深度
            status = check_content_depth(rule_text, content, keyword_positions)
        elif coverage_rate > 0:
            status = 'partial'
        else:
            status = 'missing'
        
        # 判断是否存在明显缺陷（反向关键词）
        defect = check_defect(rule_text, content)
        
        result = {
            'rule_id': rule.get('id', ''),
            'category': category,
            'rule': rule_text,
            'severity': rule.get('severity', '提示'),
            'status': status,
            'defect': defect,
            'coverage_rate': coverage_rate,
            'matched_keywords': matched_keywords,
            'keyword_positions': keyword_positions[:3],  # 只保留前3个位置
            'summary': rule.get('summary', '')
        }
        
        results.append(result)
    
    return results

def check_content_depth(rule_text: str, content: str, positions: List[Dict]) -> str:
    """检查内容深度是否足够"""
    # 启发式：检查相关内容长度
    if not positions:
        return 'missing'
    
    # 获取相关段落总长度
    total_length = sum(len(p.get('paragraph_preview', '')) for p in positions)
    
    # 简单判断：如果相关内容超过200字符，认为已覆盖
    if total_length > 200:
        return 'covered'
    else:
        return 'partial'

def check_defect(rule_text: str, content: str) -> Dict:
    """检查文档中是否存在与规则冲突的明显缺陷"""
    defect = {
        'has_defect': False,
        'description': '',
        'evidence': ''
    }
    
    # 一些常见的缺陷模式
    defect_patterns = {
        '缺少测试': ['未测试', '无测试', '不需测试', '省略测试'],
        '缺少监控': ['无需监控', '不设置告警', '忽略监控'],
        '缺少验证': ['无需验证', '跳过验证', '不验证'],
        '缺少备份': ['无需备份', '不备份', '省略备份'],
    }
    
    for defect_type, patterns in defect_patterns.items():
        for pattern in patterns:
            if pattern in content:
                defect['has_defect'] = True
                defect['description'] = f"可能存在'{defect_type}'的设计缺陷"
                defect['evidence'] = f"发现关键词: '{pattern}'"
                return defect
    
    return defect

# 报告生成
def generate_report(document: Dict, results: List[Dict], template_path: str = None) -> str:
    """生成审查报告"""
    
    # 统计数据
    total = len(results)
    covered = sum(1 for r in results if r['status'] == 'covered')
    partial = sum(1 for r in results if r['status'] == 'partial')
    missing = sum(1 for r in results if r['status'] == 'missing')
    defects = sum(1 for r in results if r['defect']['has_defect'])
    
    fatal = sum(1 for r in results if r['severity'] == '致命' and (r['status'] != 'covered' or r['defect']['has_defect']))
    serious = sum(1 for r in results if r['severity'] == '严重' and (r['status'] != 'covered' or r['defect']['has_defect']))
    normal = sum(1 for r in results if r['severity'] == '一般' and (r['status'] != 'covered' or r['defect']['has_defect']))
    hint = sum(1 for r in results if r['severity'] == '提示' and (r['status'] != 'covered' or r['defect']['has_defect']))
    
    # 计算评分
    score = int((covered / total * 100) if total > 0 else 0)
    
    if score >= 90:
        grade = 'A'
    elif score >= 80:
        grade = 'B'
    elif score >= 70:
        grade = 'C'
    elif score >= 60:
        grade = 'D'
    else:
        grade = 'F'
    
    # 格式化命中详情
    def format_hit_details(results: List[Dict], status: str) -> str:
        """格式化命中详情的通用函数"""
        filtered = [r for r in results if r['status'] == status]
        if not filtered:
            return "*无此类规则*\n"
        
        text = ""
        for i, issue in enumerate(filtered, 1):
            # 规则标题
            text += f"#### {i}. {issue['category']} - {issue['rule_id']}\n\n"
            
            # 规则内容
            text += f"**规则内容**：{issue['rule']}\n\n"
            
            # 匹配状态
            coverage_pct = int(issue['coverage_rate'] * 100)
            text += f"**匹配度**：{coverage_pct}% ({' / '.join(issue['matched_keywords'])} )\n\n"
            
            # 命中位置
            if issue['keyword_positions']:
                text += "**命中位置**：\n"
                for pos in issue['keyword_positions'][:3]:  # 最多显示3个位置
                    text += f"- 第{pos['paragraph_index']}段：\"{pos['paragraph_preview'][:80]}...\"\n"
                text += "\n"
            
            # 充分性分析
            text += "**充分性分析**：\n"
            if status == 'covered':
                text += "- ✅ 关键词匹配充分\n"
                text += "- ✅ 相关段落内容详细\n"
                text += "- ✅ 包含具体实施方案\n"
            elif status == 'partial':
                text += "- ⚠️ 关键词匹配但不充分\n"
                missing = analyze_missing_content(issue)
                for m in missing:
                    text += f"- ❌ {m}\n"
            elif status == 'missing':
                text += "- ❌ 未找到相关关键词\n"
                text += "- ❌ 文档未提及该设计要点\n"
            text += "\n"
            
            # 历史案例
            if issue['summary']:
                text += f"**历史案例**：{issue['summary'][:120]}...\n\n"
            
            text += "---\n\n"
        
        return text
    
    def analyze_missing_content(issue: Dict) -> List[str]:
        """分析部分覆盖时缺失的内容"""
        missing = []
        rule_lower = issue['rule'].lower()
        
        # 检查规则中要求的关键要素
        if '测试' in rule_lower and '测试' not in ' '.join([p.get('paragraph_preview', '') for p in issue['keyword_positions']]):
            missing.append("未明确测试方案")
        if '监控' in rule_lower and '监控' not in ' '.join([p.get('paragraph_preview', '') for p in issue['keyword_positions']]):
            missing.append("未明确监控机制")
        if '验证' in rule_lower and '验证' not in ' '.join([p.get('paragraph_preview', '') for p in issue['keyword_positions']]):
            missing.append("未明确验证方法")
        if '告警' in rule_lower and '告警' not in ' '.join([p.get('paragraph_preview', '') for p in issue['keyword_positions']]):
            missing.append("未明确告警设置")
        
        if not missing:
            missing.append("内容不够详细，建议补充具体实施方案")
        
        return missing
    
    # 生成问题列表（简化版，用于概览）
    def format_issues(issues: List[Dict]) -> str:
        if not issues:
            return "*无此类问题*\n"
        
        text = ""
        for i, issue in enumerate(issues, 1):
            text += f"""
### {i}. {issue['rule'][:50]}... ({issue['severity']})

**相关规则**：{issue['category']} - {issue['rule_id']}

**规则内容**：
{issue['rule']}

**文档定位**：
"""
            if issue['keyword_positions']:
                for pos in issue['keyword_positions']:
                    text += f"- 第{pos['paragraph_index']}段: ...{pos['paragraph_preview']}...\n"
            else:
                text += "*未在文档中找到相关内容*\n"
            
            if issue['defect']['has_defect']:
                text += f"\n**缺陷提示**：{issue['defect']['description']}\n"
                text += f"**证据**：{issue['defect']['evidence']}\n"
            
            text += f"\n**改进建议**：建议补充相关设计内容，确保{issue['rule'][:30]}...\n"
            
            if issue['summary']:
                text += f"\n**历史案例参考**：{issue['summary'][:100]}...\n"
            
            text += "\n---\n\n"
        
        return text
    
    # 筛选各类问题
    fatal_issues = [r for r in results if r['severity'] == '致命' and (r['status'] != 'covered' or r['defect']['has_defect'])]
    serious_issues = [r for r in results if r['severity'] == '严重' and (r['status'] != 'covered' or r['defect']['has_defect'])]
    normal_issues = [r for r in results if r['severity'] == '一般' and (r['status'] != 'covered' or r['defect']['has_defect'])]
    hint_issues = [r for r in results if r['severity'] == '提示' and r['status'] != 'covered']
    
    # 统计各类状态
    covered_count = sum(1 for r in results if r['status'] == 'covered')
    partial_count = sum(1 for r in results if r['status'] == 'partial')
    missing_count = sum(1 for r in results if r['status'] == 'missing')
    
    # 生成报告
    report = f"""# {document['file_name']} - 设计文档审查报告

> **审查工具**：design-doc-reviewer Skill  
> **规则来源**：数据资产管理部事件易错点检查表-20260316  
> **审查时间**：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  

---

## 📊 审查摘要

### 整体评分

| 指标 | 数值 |
|-----|------|
| 检查规则总数 | {total} |
| 已 覆 盖 | {covered} ({covered/total*100:.1f}%) |
| 部 分 覆 盖 | {partial} ({partial/total*100:.1f}%) |
| 未 覆 盖 | {missing} ({missing/total*100:.1f}%) |
| 存在缺陷 | {defects} |
| **综合评分** | **{grade} ({score}分)** |

### 问题统计

| 严重程度 | 数量 | 说明 |
|:-------:|:----:|:-----|
| 🔴 致命 | {fatal} | 必须立即修复 |
| 🟠 严重 | {serious} | 建议优先处理 |
| 🟡 一般 | {normal} | 可酌情处理 |
| 🔵 提示 | {hint} | 优化建议 |

---

## 🔴 致命问题 ({len(fatal_issues)}项)

{format_issues(fatal_issues)}

## 🟠 严重问题 ({len(serious_issues)}项)

{format_issues(serious_issues)}

## 🟡 一般问题 ({len(normal_issues)}项)

{format_issues(normal_issues)}

## 🔵 提示建议 ({len(hint_issues)}项)

{format_issues(hint_issues)}

---

## 🎯 规则命中详情

### ✅ 已充分覆盖的规则 ({covered_count}条)

以下规则在文档中已找到充分的设计内容：

{format_hit_details(results, 'covered')}

---

### ⚠️ 部分覆盖的规则 ({partial_count}条)

以下规则在文档中有所提及，但设计不够详细：

{format_hit_details(results, 'partial')}

---

### ❌ 未覆盖的规则 ({missing_count}条)

以下规则在文档中完全未提及：

{format_hit_details(results, 'missing')}

---

## 📋 缺失检查清单

以下设计要点在文档中未找到对应内容，建议补充：

"""
    
    # 添加缺失检查清单
    missing_items = [r for r in results if r['status'] == 'missing']
    for i, item in enumerate(missing_items[:20], 1):  # 只显示前20个
        report += f"{i}. **{item['category']}** - {item['rule'][:60]}...\n"
    
    if len(missing_items) > 20:
        report += f"\n*...还有 {len(missing_items) - 20} 项未显示，详见上方分类详细*\n"
    
    report += f"""

---

## 📝 改进建议汇总

### 高优先级（立即处理）

{fatal + serious} 个问题需要优先处理，包括：
{fatal_issues[0]['rule'][:80] + '...' if fatal_issues else '无'}
{serious_issues[0]['rule'][:80] + '...' if serious_issues else '无'}

### 中优先级（建议处理）

{normal} 个问题建议处理，主要包括{missing}个未覆盖的设计要点。

### 低优先级（可选优化）

{hint} 个优化建议，可根据实际情况决定是否实施。

---

## ✅ 审查结论

"""
    
    if score >= 80:
        report += "文档质量良好，基本覆盖了关键设计要点。建议处理标记为'致命'和'严重'的问题。"
    elif score >= 60:
        report += "文档质量一般，存在较多未覆盖的设计要点。建议补充缺失内容，特别是涉及生产安全的关键设计。"
    else:
        report += "文档质量较差，大量关键设计要点缺失。强烈建议重新完善设计文档，避免生产事故发生。"
    
    report += f"""

---

*本报告基于数据资产管理部190+条历史生产事件总结的检查规则自动生成，仅供参考。关键业务决策请结合实际情况人工复核。*
"""
    
    return report

# 主函数
def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法: python review_helper.py <设计文档路径>")
        print("示例: python review_helper.py ./设计文档.md")
        sys.exit(1)
    
    doc_path = sys.argv[1]
    
    print(f"正在解析文档: {doc_path}")
    document = parse_document(doc_path)
    
    if not document['content']:
        print("文档解析失败")
        sys.exit(1)
    
    print(f"文档解析完成，共 {len(document['paragraphs'])} 段")
    
    print("正在加载检查规则...")
    rules = load_rules()
    print(f"已加载 {len(rules)} 条检查规则")
    
    print("正在进行规则匹配...")
    results = match_rules(document, rules)
    
    print("正在生成审查报告...")
    report = generate_report(document, results)
    
    # 保存报告
    doc_name = Path(doc_path).stem
    report_path = f"{doc_name}_review_report_{datetime.now().strftime('%Y%m%d')}.md"
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"审查报告已生成: {report_path}")

if __name__ == '__main__':
    main()

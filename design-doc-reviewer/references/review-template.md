# {{document_name}} - 设计文档审查报告

> **审查工具**：design-doc-reviewer Skill  
> **规则来源**：数据资产管理部事件易错点检查表-20260316  
> **审查时间**：{{review_date}}  

---

## 📊 审查摘要

### 整体评分

```
综合评分：{{score}} ({{grade}})
检查规则：{{total_rules}} 条
已 覆 盖：{{covered}} 条 ({{covered_rate}}%)
未 覆 盖：{{uncovered}} 条 ({{uncovered_rate}}%)
存在缺陷：{{defects}} 条
```

### 问题统计

| 严重程度 | 数量 | 占比 | 说明 |
|:-------:|:----:|:----:|:-----|
| 🔴 致命 | {{fatal_count}} | {{fatal_rate}}% | 必须立即修复 |
| 🟠 严重 | {{serious_count}} | {{serious_rate}}% | 建议优先处理 |
| 🟡 一般 | {{normal_count}} | {{normal_rate}}% | 可酌情处理 |
| 🔵 提示 | {{hint_count}} | {{hint_rate}}% | 优化建议 |

### 分类覆盖情况

{{category_coverage}}

---

## 🔴 致命问题 ({{fatal_count}}项)

{{fatal_issues}}

---

## 🎯 规则命中详情

### ✅ 已充分覆盖的规则 ({{covered_count}}条)

以下规则在文档中已找到充分的设计内容：

{{covered_details}}

---

### ⚠️ 部分覆盖的规则 ({{partial_count}}条)

以下规则在文档中有所提及，但设计不够详细：

{{partial_details}}

---

### ❌ 未覆盖的规则 ({{missing_count}}条)

以下规则在文档中完全未提及：

{{missing_details}}

---

## 🟠 严重问题 ({{serious_count}}项)

{{serious_issues}}

---

## 🟡 一般问题 ({{normal_count}}项)

{{normal_issues}}

---

## 🔵 提示建议 ({{hint_count}}项)

{{hint_issues}}

---

## 📋 缺失检查清单

以下设计要点在文档中未找到对应内容，建议补充：

{{missing_checklist}}

---

## 📂 分类详细审查

{{category_details}}

---

## 📝 改进建议汇总

### 高优先级 (立即处理)

{{high_priority_suggestions}}

### 中优先级 (建议处理)

{{medium_priority_suggestions}}

### 低优先级 (可选优化)

{{low_priority_suggestions}}

---

## 📚 相关参考

### 参考规则文档
- [设计文档检查规则](../设计文档检查规则.md)

### 历史事件参考
{{history_references}}

---

## ✅ 审查结论

{{review_conclusion}}

---

**审查人**：AI Design Doc Reviewer  
**审查耗时**：{{review_time}}  
**下次复查建议**：{{next_review_suggestion}}

---

*本报告基于数据资产管理部191条历史生产事件总结的检查规则自动生成，仅供参考。关键业务决策请结合实际情况人工复核。*

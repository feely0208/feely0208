# Legal Skills for Claude Code

一套面向中国法律行业的 Claude Code Skill 集合，覆盖起诉状撰写、合同审阅与起草、答辩状、证据目录、质证意见、阅卷笔录等全流程法律工作场景。

## 安装方法

将本目录下的各个 skill 文件夹复制到以下位置：

```bash
cp -r legal-skills/<skill-name> ~/.claude/skills/
```

例如：

```bash
cp -r legal-skills/legal-complaint ~/.claude/skills/
cp -r legal-skills/legal-contract-drafting ~/.claude/skills/
# ... 以此类推
```

或者直接复制全部：

```bash
for d in legal-skills/*/; do
  skill=$(basename "$d")
  cp -r "$d" ~/.claude/skills/
done
```

安装完成后重启 Claude Code 即可生效。

## Skill 清单

| Skill | 名称 | 触发词 |
|-------|------|--------|
| `legal-complaint` | 起诉状撰写/生成 | 起诉状、写起诉状、起诉书、民事起诉状、告谁、我要起诉 |
| `legal-contract-drafting` | 合同草拟/起草/撰写 | 草拟合同、起草合同、写合同、拟合同、draft contract |
| `legal-contract-review` | 合同审阅/审查/批注 | 审阅合同、审查合同、看合同、改合同、review contract |
| `legal-defense-statement` | 答辩状撰写/生成 | 答辩状、写答辩状、应诉答辩、answer complaint |
| `legal-document-review` | 律师阅卷辅助工具 | 阅卷、分析这份证据、整理案卷、核对证据链 |
| `legal-evidence-catalog` | 证据目录/证据清单 | 证据目录、证据清单、提交证据、举证目录 |
| `legal-evidence-examination` | 律师质证意见 | 质证、质证意见、证据质证、做质证 |
| `legal-evidence-review-notes` | 律师阅卷笔录 | 阅卷笔录、阅卷报告、看案卷、case review |
| `legal-kb-presentation` | Legal-KB 项目演示材料生成 | Legal-KB 演示、生成演示PPT、知识库演示 |
| `chinese-doc-formatter` | 中文文书排版生成器 | 排版、格式、docx、pdf、文书、字体、行距 |

## 输出格式

各 Skill 生成的文件均存放于桌面以案件名命名的文件夹中，典型输出：

- `.docx` — 专业排版的 Word 文档
- `.pdf` — PDF 格式（由 DOCX 转换）
- `.md` — Markdown 格式
- `.html` / `.mm` — 交互式思维导图

## 依赖

Python 3.8+，以下包为部分脚本所依赖：

```bash
pip install python-docx pdfplumber pillow reportlab openpyxl xlrd beautifulsoup4
```

## 注意事项

- 本套 Skill 由 AI 生成，输出的法律文书建议经执业律师复核后使用
- 法条引用基于现行有效法律，但不保证绝对准确，使用时请自行核实
- 部分脚本依赖系统字体（如仿宋），在 macOS 上会自动回退到等效字体

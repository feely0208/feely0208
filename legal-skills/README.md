# Legal Skills for Claude Code

一套面向中国法律行业的 Claude Code Skill 集合，覆盖起诉状撰写、合同审阅与起草、答辩状、证据目录、质证意见、阅卷笔录等全流程法律工作场景。

## 安装方法（普通用户 4 步走完）

下面每一步都给了可直接复制的命令。macOS / Linux / Windows 通用；Windows 用 Git Bash 或 PowerShell（`~` 换成你的用户目录）。

### 第 1 步：拿到这套 skill（二选一）

**方式 A — 复制目录（推荐，配合主页下载）**
把本仓库 `legal-skills/` 目录整个拿到你电脑上的某个位置（本 README 就在这个目录里）。例如：

```bash
git clone https://github.com/feely0208/feely0208.git
cd feely0208/legal-skills
```

**方式 B — 直接下载 zip**
在 GitHub 页面上点 `legal-skills` 目录旁的 **Code → Download ZIP**，解压后进入解压出的 `legal-skills/` 目录。

### 第 2 步：安装 Python 依赖（只跑一次）

这些 skill 靠 Python 脚本生成 Word / PDF。先确认你有 Python 3.8+：

```bash
python3 --version
```

按需安装（`python3 -m pip` 比裸 `pip` 更稳）：

```bash
# 必装：生成 Word 文档 + 出 PDF（兜底渲染，跨平台无需 Word/LibreOffice）
python3 -m pip install python-docx reportlab

# 要「读取」当事人发来的输入文件时再装：
#   读 PDF 输入        → pdfplumber
#   读 Excel .xlsx    → openpyxl
#   读老式 .xls       → xlrd
python3 -m pip install pdfplumber openpyxl xlrd
```

> 若提示 `externally-managed-environment`（部分系统自带 Python 的保护机制），在命令后加 `--user`，或改用 `brew install python` / `pyenv` 装的独立 Python。
> 想「出带 Word 排版的高清 PDF」而非兜底 PDF，可另装 `docx2pdf`（需本机有 Microsoft Word）——不装也没关系，兜底方案已保证中文 PDF 能出。

### 第 3 步：复制到 Claude Code 技能目录

```bash
# 复制全部 10 个（或只挑你要的：cp -r legal-skills/legal-complaint ~/.claude/skills/）
for d in legal-skills/*/; do
  skill=$(basename "$d")
  mkdir -p ~/.claude/skills
  cp -r "$d" ~/.claude/skills/
done
```

然后**重启 Claude Code**（关掉重开，或按提示 reload skills）。

### 第 4 步：验证可用

新开一个 Claude Code 会话，随便打一句触发词，例如：

```
帮我写一份民事起诉状，原告张三诉被告李四民间借贷
```

看到它开始读材料、并在桌面生成以案件名命名的文件夹（内含 `.docx` / `.pdf` / `.md` / 思维导图），就说明装好了。

---

## 关于 `legal-kb-presentation`（本机/项目专用）

这个 skill 是为 **Legal-KB 知识库项目**定制的演示材料生成器，和前 9 个通用 skill 不同：

- 额外依赖：`python-pptx`、`openai`、`requests`，并要设 `AGNES_API_KEY`（调用 Agnes AI 画图/出视频）
- 默认输出/知识库存放在作者本机路径（`/Users/mac/Legal-KB` 等），普通用户需通过 `--kb-path` / `--output` 参数改成自己的路径

```bash
python3 -m pip install python-pptx openai requests
export AGNES_API_KEY=你的key
python3 legal-kb-presentation/scripts/generate_all.py --kb-path 你的知识库路径 --output 输出目录
```

**只想要前 9 个通用法律 skill 的用户可以忽略本段**，第 2 步不必装这些包。

---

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
| `chinese-doc-formatter` | 中文文书排版生成器 | 排版、格式、docx、pdf、文书、字体、行距 |
| `legal-kb-presentation` | Legal-KB 项目演示材料生成（**本机专用**，见上文） | Legal-KB 演示、生成演示PPT、知识库演示 |

## 输出格式

各 Skill 生成的文件默认存放于桌面以案件名命名的文件夹中，典型输出：

- `.docx` — 专业排版的 Word 文档
- `.pdf` — PDF 格式（优先用 Word/LibreOffice 转；都没有时用 reportlab 兜底渲染，跨平台可出中文）
- `.md` — Markdown 格式
- `.html` / `.mm` — 交互式思维导图

## 注意事项

- 本套 Skill 由 AI 生成，输出的法律文书建议经执业律师复核后使用
- 法条引用基于现行有效法律，但不保证绝对准确，使用时请自行核实
- 部分脚本依赖系统字体（如仿宋/宋体）；找不到时会**自动回退**到系统等效字体或 reportlab 内置中文字体，不影响生成

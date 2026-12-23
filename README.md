# 雅思同义词 538

一个雅思同义词背词网站：纯前端（原生 HTML/CSS/JS）+ Python 数据脚本，无需后端即可部署为静态站。

## 特性

- **第 1–5 章共 4351 词**，第 1 章为 538 考点词，第 2 章功能考点词、第 3 章分类核心词、第 4 章 A 类通用词、第 5 章 G 类通用词
- **同近义词点击跳转**：点击任意同义词/近义词可跳到对应词卡
- **例句与发音**：每个词带双语例句，支持有道语音朗读（dictvoice），失败自动回退浏览器语音合成
- **多义词义项级例句**：点击词卡上的义项标签，切换显示该义项对应的例句（共 822 个多义词、1700+ 条义项例句）
- **阅读生词本**：来自 Chrome 划词插件（`../ielts-reader-extension`）的生词，按来源文章分组；本地存 `ielts_syn_v1` 的 `rv` 字段，云端表 `reading_vocab`（扩展通过 content script + postMessage 交给页面写云端）
- **SRS 间隔记忆**：学习进度存于浏览器 localStorage（键 `ielts_syn_v1`）

## 目录结构

```
web/       前端（index.html / app.js / style.css / data.js）
data/      词库数据与义项例句源文件（sense_examples_ch*.py 等）
scripts/   数据处理、词典抓取与构建脚本
```

## 构建

```bash
python scripts/merge_sense_examples.py   # 合并各章义项例句 → data/sense_examples.json
python scripts/build_web_data_v2.py      # 生成 web/data.js
```

## 线上地址

https://ielts-synonym-538.app.workbuddy.host/

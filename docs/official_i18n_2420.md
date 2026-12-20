# Antigravity 2.42.0 官方语言包对账与停更说明

日期：2026-12-21

## 结论

本项目冻结，不再跟进 Antigravity 新版本或新增词条。触发原因是官方客户端已经内置了覆盖度很高的官方中文语言包，只是默认没有向普通用户开放语言开关。继续维护独立词典会与官方翻译重复，并不断落后于客户端更新。

## 核验事实

核验对象为 Windows 版 Antigravity **2.42.0**：

| 项目 | 结果 |
|------|------|
| `Antigravity.exe` 与 `resources/bin/language_server.exe` | Google LLC 有效签名 |
| `language_server.exe` | 251,691,160 字节，SHA-256 `2d697d329d0653b2cc0252898e2bf59e877d977aa9e53e554c89f8a6dc91073c` |
| 内嵌 UI ZIP | 包含 `index.html`、`main.js` 和 30 份 `i18n/*.json` |
| `main.js` | 15,497,402 字节，SHA-256 `99440909c1456a2bfd01f9c5afd20f7df7e9cef1efe98c496e40aa7a5e3990d2` |
| 官方 `i18n/en.json` 与 `i18n/zh-CN.json` | 各 7,311 条，键集合一致 |
| `zh-CN.json` 中文覆盖 | 7,003 / 7,311 条含中文；`main.js` 引用的 7,246 个消息 ID 中 6,940 条含中文 |
| i18n 开关 | `i18n` 默认 `feature.enabled: false`；需宿主、账号 cohort 与 `enable-i18n` 自定义标志同时命中才启用 |
| 隐藏的语言入口 | `main.js` 已包含语言选择器（“Language / 应用界面的显示语言”），但 `enabled` 为 false 时不渲染 |
| `locale` 优先级 | URL `?locale=` > 持久化的 `agy.locale` > `window.__APP_CONFIG__.locale` > `navigator.languages`；i18n 未启用时仍强制使用 `en` |
| `language_server.exe -locale=zh-CN` | 参数存在，只会把 `"locale":"zh-CN"` 注入页面配置，不会打开 `enable-i18n` |
| Electron 外壳参数 | `dist/lsDefaults.js` 的 `baseLsArgs()` 没有传入 `-locale`，应用外直接加该参数无效 |

因此，“官方已经做了中文但没放出来”基本属实：资源、语言选择器和绝大部分界面译文都已随官方二进制发布，但普通启动路径默认关闭；无法仅凭二进制判断官方是尚未完成、灰度中还是内部专用。

## 与本项目的关系

本项目长期采用不修改安装目录的 CDP 运行时词典注入，官方内置语言包则位于 `language_server.exe` 中且默认关闭。既然官方已经提供覆盖度较高的 `zh-CN` 译文和语言选择器，继续维护独立词典只会重复官方工作并随客户端版本持续滞后，因此本项目冻结。仓库保留历史脚本、词典与审计工具供查阅或离线备用，不再追新版本，也不把启用官方隐藏开关作为本项目的维护内容。

## 本次词典对账

以官方 2.42.0 `en.json` / `zh-CN.json` 为依据，只处理 `main.js` 实际引用的 7,246 个消息 ID，并排除含 `$VAR$`、`$1`、ICU `{...}`、HTML 标签、换行、过短片段或常见介词/量词片段的条目；官方同一英文存在多个不同中文译文时视为歧义，不自动覆盖或新增。

- 官方纯文本已翻译唯一键：4,017 个；
- 现有词典按官方唯一译文修订：1,226 条；
- 保留既有审阅覆盖项（`docs/translation_sources.json` 的 42 条替换记录关联键）：28 个匹配键不改写；
- 新增官方译文条目：1,263 条，写入 `dicts/ui_official_2420.json`；
- 合并后词典总计：**5,968 条**；
- 同步调整与官方措辞相关的固定回归预期（如 `Change`、`Application`、`Customize Sidebar` 及草稿量词），既有 42 条审阅记录保持不变。

对 2.42.0 `main.js` 的离线 bundle 审计（`audit_bundle.py`）：

| 指标 | 合并前 | 合并后 |
|------|--------|--------|
| `exact_dictionary_matches` | 718 | 780 |
| `short_case_dictionary_matches` | 353 | 427 |
| `new_candidates` | 3,712 | 3,682 |
| `possible_rewrites` | 13 | 24 |

`new_candidates` 下降有限是正常的：官方界面文案通过 `chrome.i18n.getMessage(id)` 在运行时取词，英文原文并不都以字面量出现在 `main.js` 中；本次新增的 1,263 条主要补的是这类运行时消息。

## 已知限制与停更原因

- 官方语言包并非 100% 覆盖：部分重复消息 ID 的 `zh-CN` 仍为英文，套餐/模式名称等少量文案来自服务端或不在语言包中；
- 启用官方包需要非公开开关或开发者模式，均不属于官方支持行为；
- 独立运行时词典无法完美区分未知用户内容，且需要持续逐版审计；既然官方已内置大量翻译，继续维护的收益和必要性都已很低；
- 仓库保留历史脚本、词典、审计工具和 2.42.0 对账结果，供查阅或离线备用，不再接受新版本适配与新增词条维护请求。

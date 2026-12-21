# OpenClash Loon Rules

把 [Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) 同步为 OpenClash（Mihomo）规则集。原 Loon 仓库不改，机场订阅不公开。

## 奶昔原订阅直接覆写（单链接）

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Nexitally.conf
```

在 OpenClash 正常添加奶昔 Clash/Mihomo 配置。打开「覆写模块 → 添加新模块 → 订阅链接」，粘贴上方地址，仅匹配这份机场配置。停用其他整表规则覆写，启用并重启。请停用旧版模块。停用本模块并重启即可恢复机场规则。

- 适用于含 Proxies、AI、🎯Direct、✈️Final 等原有 22 组且没有 wallet 的奶昔原配置。模块追加 wallet 手选组，保留节点、已有策略组及图标和 DNS。请在面板里为 AI、wallet 各选节点。若已有 wallet 或组名不同，请勿直接套用。
- 整体替换 rules 和 rule-providers。01-AI 优先，03-Proxies（推送）与 04-Apple 固定 DIRECT，不跟随 Apple 组。兜底为 ✈️Final。28 份列表复用仓库同步结果，每小时检查更新。未添加 SOCKS5。
- 需要支持 [YAML] 强制覆盖及数组追加的 OpenClash 版本。更新机场后若组名改变，请先核对引用。

## Stash 覆写

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Loon-Rules.stoverride
```

适用于奶昔原始订阅（已有 AI、Proxies、🎯Direct、✈️Final 等组）。若已单独添加 wallet，请先停用旧钱包覆写，避免同名。推荐 Stash 5.1 或更高版本。

在 Stash「覆写 → ＋ → 从 URL 添加」导入上方地址。已订阅时更新覆写并重新载入配置。不要叠加其他整表规则覆写。追加 wallet 手选组，保留机场节点和原组图标。完整替换规则及规则集。01-AI 优先，03 推送与 04 普通 Apple 直连，兜底走 ✈️Final。请分别为 AI 和 wallet 选择节点。停用此覆写并重新载入即可恢复机场规则。

[Stash 覆写格式](https://stash.wiki/en/configuration/override)

## 同步与验证

- GitHub Actions 每 6 小时检查 Loon 最新版本；先转换，再通过 OpenClash 覆写引擎与 Mihomo 验证，然后才发布。规则结构不兼容时保留上一版并生成报告。
- [来源与条数](manifest.json)；[规范化记录](conversion-report.tsv)；[原来源与许可](https://github.com/qjw951215-collab/Loon-Rules#来源与匹配顺序)。不纳入 Loon 的改写或 MitM 插件。
- 模块使用 OpenClash 的 [`[YAML]` 覆写格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)。主配置不公开机场凭据，实际使用的主 YAML 请勿提交至仓库。旧版 OpenClash 若没有「覆写模块 → 订阅链接」，不能直接按这套方式导入。

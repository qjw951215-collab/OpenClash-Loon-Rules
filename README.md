# OpenClash Loon Rules

把 [Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) 同步为 OpenClash（Mihomo）规则集。原 Loon 仓库不改，机场订阅不公开。

## 奶昔原订阅直接覆写（单链接）

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Nexitally.conf
```

在 OpenClash 正常添加奶昔 Clash/Mihomo 配置。打开「覆写模块 → 添加新模块 → 订阅链接」，粘贴上方地址，仅匹配这份机场配置。停用其他整表规则覆写，启用并重启。不要同时使用下方模板方案。停用本模块并重启即可恢复机场规则。

- 适用于含 Proxies、AI、🎯Direct、✈️Final 等原有 22 组且没有 wallet 的奶昔原配置。模块追加 wallet 手选组，保留节点、已有策略组及图标和 DNS。请在面板里为 AI、wallet 各选节点。若已有 wallet 或组名不同，请勿直接套用。
- 整体替换 rules 和 rule-providers。01-AI 优先，03-Proxies（推送）与 04-Apple 固定 DIRECT，不跟随 Apple 组。兜底为 ✈️Final。28 份列表复用仓库同步结果，每小时检查更新。未添加 SOCKS5。
- 需要支持 [YAML] 强制覆盖及数组追加的 OpenClash 版本。更新机场后若组名改变，请先核对引用。

## 另一种方式：两份文件分别导入

1. **主配置 YAML**：[公开模板](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/OpenClash.template.yaml)只有策略组、原图标和一个节点订阅占位地址。把私下拿到的实际配置保存为 `OpenClash-Loon-Base.yaml`，从「配置文件管理」导入。主配置不含 `rules` 或 `rule-providers`；不要单独切换启用。
2. **覆写模块订阅**：
   ```text
   https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/OpenClash-Loon-Rules.conf
   ```
   到 OpenClash 的「覆写模块」添加「订阅链接」，匹配配置填 **`/etc/openclash/config/OpenClash-Loon-Base.yaml`**（以实际上传的完整路径为准），不要选 `all`。只对这份配置启用本模块，避免与其他整表覆写叠加。保存、选用主配置后重启 OpenClash。
3. 策略组选择真正的机场节点。若机场返回需在后台开启「订阅获取」的提示，先开启后再下载。路由器仍使用原有 DNS 和插件设置。

覆写仅注入 `rule-providers` 和 `rules`，不改节点订阅、组名、图标或出口选择。覆写文件含 28 个规则集的引用与完整顺序、两个 GEOIP 和最终兜底；未命中时走 `Proxies`，不再需要 `✈️Final`。原 Loon 仓库的兜底不改。规则数据由 Mihomo 定期刷新。所有组从同一个机场手动选节点；`wallet` 独立，`🎯Direct` 默认直连。

## Stash 覆写

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Loon-Rules.stoverride
```

在 Stash「覆写 → ＋ → 从 URL 添加」使用上面这条，不要导入 OpenClash 的 `.conf`。此覆写与 OpenClash 共享同一套规则，只替换规则列表，不创建或覆盖策略组，不更改节点与图标。主配置须已有同名策略组（包括小写 `wallet`、`🎯Direct` 和 `Proxies`）；可以搭配已含 22 个组的无规则主配置。启用时不要和其他整表分流覆写叠加。 [Stash 覆写格式](https://stash.wiki/en/configuration/override)

## 同步与验证

- GitHub Actions 每 6 小时检查 Loon 最新版本；先转换，再通过 OpenClash 覆写引擎与 Mihomo 验证，然后才发布。规则结构不兼容时保留上一版并生成报告。
- [来源与条数](manifest.json)；[规范化记录](conversion-report.tsv)；[原来源与许可](https://github.com/qjw951215-collab/Loon-Rules#来源与匹配顺序)。不纳入 Loon 的改写或 MitM 插件。
- 模块使用 OpenClash 的 [`[YAML]` 覆写格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)。主配置不公开机场凭据，实际使用的主 YAML 请勿提交至仓库。旧版 OpenClash 若没有「覆写模块 → 订阅链接」，不能直接按这套方式导入。

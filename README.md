# OpenClash Loon Rules

## 项目与订阅总目录

**整套分流**　按客户端选一个入口。Stash 可使用独立策略组覆写适配其他兼容机场；分流覆写仍追加 `wallet`。OpenClash 保持原要求（已有奶昔同名策略组，且没有 `wallet`）。分流覆写会替换原分流规则和规则集。

| 客户端 | 订阅或配置 | 使用说明 |
| --- | --- | --- |
| Stash | [分流覆写](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Loon-Rules.stoverride) · [独立策略组覆写](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Nexitally-Groups.stoverride) | [导入覆写](#stash-覆写) |
| OpenClash | [覆写模块链接](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Nexitally.conf) | [导入模块](#openclash-module) |
| Loon | [远程配置示例](https://raw.githubusercontent.com/qjw951215-collab/Loon-Rules/main/Remote.txt) · [本地规则](https://raw.githubusercontent.com/qjw951215-collab/Loon-Rules/main/Loon-Rule.txt) | [选择一种方式](https://github.com/qjw951215-collab/Loon-Rules) |

**单项规则**　只想补充某一项功能时，复制对应客户端的链接。已启用整套分流的用户，请先检查是否重复添加同名组或规则。

| 功能 | Stash | Shadowrocket |
| --- | --- | --- |
| Siri、ChatGPT 与 Apple | [覆写](https://raw.githubusercontent.com/qjw951215-collab/Apple-ai/main/SiriAI.stoverride) · [说明](https://github.com/qjw951215-collab/Apple-ai) | [模块](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-AI/main/AppleAI.sgmodule) · [说明](https://github.com/qjw951215-collab/Shadowrocket-AI) |
| [钱包分流](https://github.com/qjw951215-collab/stable-wallet-rules) | [覆写](https://raw.githubusercontent.com/qjw951215-collab/stable-wallet-rules/stash/wallet-auto.stoverride) | [模块](https://raw.githubusercontent.com/qjw951215-collab/stable-wallet-rules/shadowrocket/wallet.srmodule) |
| [去广告](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock) | [覆写](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/main/AdBlockLite.stoverride) | [模块](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/main/AdBlockLite.sgmodule) |
| [国内直连](https://github.com/qjw951215-collab/Shadowrocket-CN) | [独立覆写](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.stoverride) · [规则集](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.yaml) | [模块](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-CN/main/ChinaDirect.sgmodule) |
| [TikTok](https://github.com/qjw951215-collab/shadowrocket-tiktok) | [覆写（仅限无同名组）](https://raw.githubusercontent.com/qjw951215-collab/shadowrocket-tiktok/main/TikTok.stoverride) | [模块](https://raw.githubusercontent.com/qjw951215-collab/shadowrocket-tiktok/main/TikTok.srmodule) |

AdGuard Home 可单独订阅[去广告清单](https://raw.githubusercontent.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/main/AdGuardHome.txt)。

**维护规则**　[Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) 计划每 4 小时从 [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI)、[stable-wallet-rules](https://github.com/qjw951215-collab/stable-wallet-rules)（`stash` 分支）、[Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock)、[shadowrocket-tiktok](https://github.com/qjw951215-collab/shadowrocket-tiktok) 和 [Shadowrocket-CN](https://github.com/qjw951215-collab/Shadowrocket-CN) 拉取规则。本仓库每 4 小时检查一次 Loon 的更新，校验通过后发布给 Stash 和 OpenClash。

[查看 Loon 同步记录](https://github.com/qjw951215-collab/Loon-Rules/actions/workflows/sync.yml) · [查看本仓库同步记录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/actions/workflows/sync.yml)

**统一维护入口**　[维护总表与更新顺序](maintenance/README.md) · [公开订阅路径登记表](maintenance/subscription-registry.json) · [旧链接巡检记录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/actions/workflows/subscription-audit.yml)。巡检每 4 小时运行，检查现有公开链接及同步状态，不改任何规则或机场订阅。

**工具与应用**

- [Stash 磁贴](https://github.com/qjw951215-collab/Stash-Cards) · 查看服务连通性、节点和出口地区。
- [LibreTV iOS](https://github.com/qjw951215-collab/LibreTV-iOS) · iPhone 和 iPad 视频播放器。

---

把 [Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) 同步为 OpenClash（Mihomo）规则集。原 Loon 仓库不改，机场订阅不公开。

<a id="openclash-module"></a>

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

单独使用时适用于奶昔原始订阅（已有 AI、Proxies、🎯Direct、✈️Final 等组）。其他机场可配合下方独立策略组覆写使用。若已单独添加 wallet，请先停用旧钱包覆写，避免同名。使用通用策略组覆写需要 Stash 5.1 或更高版本。

在 Stash「覆写 → ＋ → 从 URL 添加」导入上方地址。已订阅时更新覆写并重新载入配置。不要叠加其他整表规则覆写。追加 wallet 手选组，保留机场节点和原组图标。完整替换规则及规则集。01-AI 优先，03 推送与 04 普通 Apple 直连，兜底走 ✈️Final。请分别为 AI 和 wallet 选择节点。停用此覆写并重新载入即可恢复机场规则。

### Stash 独立策略组覆写（其他机场也可用）

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Nexitally-Groups.stoverride
```

直接在 Stash 添加兼容的机场原订阅，无需把私人订阅地址填写到本仓库，也不需要在线转换兼容的订阅。启用两份覆写，按以下顺序从上到下排列：

1. 奶昔策略组 · 通用 Stash：仅完全替换原策略组，复用奶昔原来的 22 组、名称、图标、顺序与组间引用；不写入任何机场节点、节点提供器或分流规则。`include-all: true` 自动纳入当前配置的顶层节点及节点提供器；🎯Direct 仍优先提供 DIRECT。
2. Loon 分流 · Stash：保持原链接与文件不变，继续替换规则及规则集，并追加 wallet，最终共 23 组。

换机场时，只需要切换 Stash 主配置并更新/重新载入，保留这两份覆写。原机场规则如果引用已移除的策略组，必须搭配兼容的分流覆写；不要单独启用策略组覆写后继续使用依赖旧组名的规则。停用或调整其他会完全替换策略组的本地覆写；仅追加本地节点的覆写可以保留，链式代理的前置节点名称需要在当前配置中存在。兼容性依赖于 Stash 能解析的新机场节点协议与订阅格式。

[Stash 覆写格式](https://stash.wiki/en/configuration/override)

## TikTok 登录和视频分流

OpenClash 与 Stash 的整套分流复用现有 `Tiktok` 策略组。更新原覆写并刷新 `26-Tiktok` 规则集即可，无需新建组。使用规则模式，测试时在该组固定同一个可用节点。

- `26-Tiktok` 在 Microsoft 之前匹配，补充海外服务与验证、账号资源、视频 CDN 别名。只匹配指定的域名或子域，保留其他 `edgesuite.net` 服务的原策略。
- 在广告拒绝之后、国内直连之前，对 `tiktokcdn.com.wsdvs.com`、`tiktokcdn.com.w.kunlunsl.com`、`ttlivecdn.com.wsdvs.com` 及其子域单独分流。其他使用相同 CDN 的请求保持原策略。不要整体代理 `snssdk.com`、`byteimg.com`、`ttwebview.com` 或 `ibytedapm.com`。
- 这些补充由本仓库生成，不改上游 Loon。来源参考 [Netify](https://www.netify.ai/resources/applications/tiktok)、[公开域名样本](https://github.com/Salad360/tiktok-domains/blob/main/domains.txt) 和 [DNS 记录](https://dnsrepo.noc.org/?domain=v3.tiktokcdn.com.)。只有客户端识别到相应主机名时才会命中，域名分流测试不代表实际 App 登录或播放成功。

## 同步与验证

- GitHub Actions 每 4 小时检查 Loon 最新版本，计划于北京时间 02:23、06:23、10:23、14:23、18:23、22:23 运行。先转换，再通过 OpenClash 覆写引擎与 Mihomo 验证，然后才发布。规则结构不兼容时保留上一版并生成报告。
- 2027-01-02：按维护者要求同步撤回上游新增的 AWAvenue 去广告规则，保留原订阅链接、其他来源、配置及保护例外。更新后的实际命中以客户端日志为准。
- [来源与条数](manifest.json)；[规范化记录](conversion-report.tsv)；[原来源与许可](https://github.com/qjw951215-collab/Loon-Rules#来源与匹配顺序)。不纳入 Loon 的改写或 MitM 插件。
- 模块使用 OpenClash 的 [`[YAML]` 覆写格式](https://github.com/vernesong/OpenClash/blob/master/.github/skills/openclash-user-guide/16-overwrite-module-format.md)。主配置不公开机场凭据，实际使用的主 YAML 请勿提交至仓库。旧版 OpenClash 若没有「覆写模块 → 订阅链接」，不能直接按这套方式导入。

## 支持项目 / Support this project

如果这个项目为你节省了时间、解决了实际问题，欢迎自愿请维护者喝杯咖啡，支持项目后续工作，包括规则同步、规范化校验与 Stash／Mihomo 兼容性核对。每一份鼓励都能让持续维护多一份动力。

| 支付宝 | 微信支付 |
| :---: | :---: |
| <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg" alt="支付宝自愿赞赏二维码" width="180"></a> | <a href="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg"><img src="https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg" alt="微信自愿赞赏二维码" width="180"></a> |
| [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/alipay.jpg) | [查看原图](https://raw.githubusercontent.com/qjw951215-collab/Solar-Multi-Model-MCP/main/docs/assets/support/wechat.jpg) |

**赞赏完全自愿。** 本仓库现有免费功能和使用方式保持不变，是否赞赏不影响下载、订阅或更新，也不承诺额外服务。感谢每一位使用、反馈和支持此项目的朋友！

欢迎 Star 或通过 [Issues](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/issues) 提交问题；请不要附上账号、密码或私有订阅地址。

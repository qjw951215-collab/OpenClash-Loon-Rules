# 统一维护与旧链接保护

这是既有 OpenClash-Loon-Rules 仓库的维护入口，不是新订阅服务器。无需更换任何客户端原有订阅。

## 仓库分工

| 仓库 | 用途 | 计划（北京时间） |
| --- | --- | --- |
| [Apple-ai](https://github.com/qjw951215-collab/Apple-ai) | Stash Siri / Apple AI 独立覆写 | 每 4 小时，00:17 起 · [记录](https://github.com/qjw951215-collab/Apple-ai/actions/workflows/stash.yml) |
| [Shadowrocket-AI](https://github.com/qjw951215-collab/Shadowrocket-AI) | 独立 Apple AI 模块；保持原工作流 | 每日 04:17 · [记录](https://github.com/qjw951215-collab/Shadowrocket-AI/actions/workflows/shadowrocket.yml) |
| [shadowrocket-tiktok](https://github.com/qjw951215-collab/shadowrocket-tiktok) | TikTok 专项规则 | 每 4 小时，00:37 起 · [记录](https://github.com/qjw951215-collab/shadowrocket-tiktok/actions/workflows/update.yml) |
| [Shadowrocket-Stash-AdBlock](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock) | 去广告规则 | 每 4 小时，00:47 起 · [记录](https://github.com/qjw951215-collab/Shadowrocket-Stash-AdBlock/actions/workflows/update.yml) |
| [Shadowrocket-CN](https://github.com/qjw951215-collab/Shadowrocket-CN) | 国内直连 | 每 4 小时，01:23 起 · [记录](https://github.com/qjw951215-collab/Shadowrocket-CN/actions/workflows/update.yml) |
| [stable-wallet-rules](https://github.com/qjw951215-collab/stable-wallet-rules) | 钱包专项规则 | 保留原分支，按需维护 |
| [Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) | **核心整合规则**，从五个专项来源合并 | 每 4 小时，01:53 起 · [记录](https://github.com/qjw951215-collab/Loon-Rules/actions/workflows/sync.yml) |
| [OpenClash-Loon-Rules](https://github.com/qjw951215-collab/OpenClash-Loon-Rules) | **统一维护入口**，转换 Loon 快照供 Stash / OpenClash 使用 | 每 4 小时，02:23 起 · [记录](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/actions/workflows/sync.yml) |
| [Stash-Cards](https://github.com/qjw951215-collab/Stash-Cards) | Stash 磁贴和图标 | 按需维护 |
| [Adaptive-Subscriptions](https://github.com/qjw951215-collab/Adaptive-Subscriptions) | 动态订阅转换器 | 完整保留现有部署与代码；不检查私人生成链接 |
| [LibreTV-iOS](https://github.com/qjw951215-collab/LibreTV-iOS) | 独立应用 | 按原项目维护；不变更代码 |

定时任务的计划顺序为专项来源 → Loon 整合 → OpenClash / Stash 转换 → 链接巡检（02:43 起，每 4 小时）。GitHub 定时任务可能延迟、跳过，实际依赖不是强制串行。OpenClash 转换使用固定 Loon commit 快照，原有校验与失败保留上一版的机制维持不变。

## 兼容性保护

- [订阅路径登记表](subscription-registry.json) 基于当前公开仓库与分支，包含 168 个现存公开文件路径（含规则列表、模块、覆写、相关脚本、图标和公开示例数据）。不是 168 条独立的客户端订阅。
- 每 4 小时由 [旧链接巡检工作流](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/actions/workflows/subscription-audit.yml) 用原始 Raw URL 实际读取文件，检查非空和部分格式；同时只读检查规则同步记录。查看工作流运行的 Summary，失败路径将被列出。新失败不会自动改写或删除订阅。
- 不要求跨仓库写入权限、个人访问令牌、机场账号或私人订阅。巡检只使用公开 GitHub 地址。未登记的个人链接、已停用的旧文件、外部转换服务的加密订阅与实际客户端联网情况不在巡检范围。
- 不删除、改名、归档或转私有任何仍提供订阅、依赖文件或部署源码的仓库；不移除历史分支文件。改动规则生成脚本前检查原规则文件路径和优先级，保持 Apple AI、ChatGPT、TikTok 与国内直连之间的既有保护。
- 如需新增公开入口，在登记表新增其原仓库、分支和路径，运行巡检验证。未经确认不可删除已登记路径。

巡检仅做 HTTP 与基本结构检查，不替代 Mihomo 配置验证、Loon/Stash/Shadowrocket 真机运行验证。

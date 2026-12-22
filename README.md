# Stash 独立策略组覆写

本分支仅维护奶昔风格的 Stash 策略组（22 个原始手选组、图标和排序）。不包含机场节点、订阅、私人凭据、分流规则或 OpenClash 配置。

## 订阅链接

```text
https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/stash-groups/Stash-Nexitally-Groups.stoverride
```

需要 Stash 5.1 或以上版本。先在 Stash 导入兼容的机场订阅，再按从上到下的顺序启用：

1. 私人节点覆写（可选，仅追加节点，不替换策略组）。
2. 本分支策略组覆写（替换当前机场策略组，自动纳入当前节点及节点提供器）。
3. [原有 Loon 分流覆写](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/Stash-Loon-Rules.stoverride)（继续使用原规则，追加 wallet）。

最终共 23 组。换机场时，确认私人链式代理所引用的前置节点仍存在。请勿同时启用其他整体替换策略组的覆写；请勿将私人节点或订阅提交到本仓库。

[返回主分支](https://github.com/qjw951215-collab/OpenClash-Loon-Rules/tree/main) | [Stash 覆写官方文档](https://stash.wiki/configuration/override)

主分支原策略组链接保留作为兼容入口，分流和 OpenClash 仍在主分支独立维护。

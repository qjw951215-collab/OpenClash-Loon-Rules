# OpenClash Loon Rules
把 [Loon-Rules](https://github.com/qjw951215-collab/Loon-Rules) 的 `Loon-Rule.txt` 转成 OpenClash（Mihomo）可读的规则集，保留原匹配次序及策略目标。不修改原仓库。

- [订阅配置模板](https://raw.githubusercontent.com/qjw951215-collab/OpenClash-Loon-Rules/main/OpenClash.template.yaml)：完整 YAML，不是覆写。这个公开文件只有占位订阅地址，不可当作个人订阅直接导入。实际使用在本地将 `proxy-providers.airport.url` 替换为原始机场链接，保留 URL 的完整编码后再导入。不要把填好的文件提交到 GitHub。OpenClash 若代管 DNS，沿用路由器原有设置。
- 28 份远程规则集拆分自当前 Loon 快照，两条 GEOIP 与一条最终兜底保留在主配置末尾；[manifest.json](manifest.json) 记录来源提交及条数。[conversion-report.tsv](conversion-report.tsv) 记录四处等价网段规范化。可选 Loon 插件不属于主规则；它的 HTTP Rewrite 和 MitM 不纳入。
- 仅一个机场 provider，23 个策略组都能直接手选更新后的节点。`wallet` 单独选择出口；`🎯Direct` 在首次运行时默认选择 `DIRECT`，保留手选其他节点。无额外地区组、无固定 SOCKS5、无代理节点凭据。
- GitHub Actions 每 6 小时检查一次 Loon 最新提交，转换后由 Mihomo 验证再更新同一路径。若出现不能等价转换的规则、新策略组或分段顺序变化，保留上一版并在失败任务给出报告；需要重新生成主配置来采用结构变化。GitHub 调度不保证准点。
- 当机场返回开启订阅的提示而非节点时，先在机场后台开启窗口再更新；链接关闭期间不会同步新节点。配置和规则验证不等于实体路由器实测。
- [来源与许可](https://github.com/qjw951215-collab/Loon-Rules#来源与匹配顺序)；随仓库同步保留现有来源说明和许可证文件。仅使用 Loon 主规则，不合并机场分流规则。

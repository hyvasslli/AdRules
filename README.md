# AdRules

[编辑小众直连](https://github.com/hyvasslli/AdRules/edit/main/Direct.list) · [编辑广告拦截](https://github.com/hyvasslli/AdRules/edit/main/Ad.list)

## HyDirect 小众直连

在 Direct.list 末尾另起一行。只放行一个主机使用 `host, www.example.com, direct`，放行主域和全部子域使用 `host-suffix, example.com, direct`。不要填协议、端口或路径。不要写入公共后缀、共享平台根域、私人地址或与广告及代理策略冲突的域名。移出本表后会继续匹配客户端其余分流。

## HyAds 广告拦截

[编辑误拦白名单](https://github.com/hyvasslli/AdRules/edit/main/Allow.list) · [上游来源和许可证](upstream/README.md)

合并版包含 blackmatrix7 的静态快照和个人规则。原 Ad.list 和 Ad.yaml 仍只包含个人规则。迁移时更新 HyAds 链接，移除原 Advertising 与 Advertising_Domain 分流订阅，保留独立的重写。

Allow.list 每行一个完整域名，排除同名 host 和 host-suffix。若上级后缀、通配符或关键词仍会拦截该主机，构建会报错。白名单不指定出口。需要固定直连时另加直连规则。

个人广告与追踪拦截规则，覆盖红果短剧、字节系、第三方广告联盟、Adjust、航旅纵横及微信广告。规则对所有应用生效。商品图片、视频和归因跳转可能受影响，遇到误拦可先暂停该订阅排查。

## Quantumult X

在已有的 `[filter_remote]` 下按需添加对应行。HyAds 在前，HyDirect 在后。两者均开启插入资源，避免被本地 host-keyword 点号兜底提前匹配。已有更高优先级的例外时先检查冲突。

```ini
https://raw.githubusercontent.com/hyvasslli/AdRules/main/HyAds.list, tag=HyAds, force-policy=reject, inserted-resource=true, update-interval=86400, opt-parser=false, enabled=true
https://raw.githubusercontent.com/hyvasslli/AdRules/main/Direct.list, tag=HyDirect, force-policy=direct, inserted-resource=true, update-interval=86400, opt-parser=false, enabled=true
```

首次更新成功并确认命中后，可删除本地重复条目。保留独立的 DNS、其他分流和重写设置。

## Clash Meta / Mihomo

将下列子项合并到现有配置，保留其他规则。在需要保留的白名单之后、国内分流及 MATCH 之前放置 RULE-SET。通配符使用 DOMAIN-REGEX，需要支持该类型的内核。

```yaml
rule-providers:
  HyAds:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/hyvasslli/AdRules/main/HyAds.yaml
    path: ./ruleset/HyAds-merged.yaml
    interval: 86400

  HyDirect:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/hyvasslli/AdRules/main/Direct.yaml
    path: ./ruleset/HyDirect.yaml
    interval: 86400

rules:
  - RULE-SET,HyAds,REJECT,no-resolve
  # 其他广告拦截和专用分流在此处优先匹配
  - RULE-SET,HyDirect,DIRECT
```

## 更新

直连只编辑 [Direct.list](https://github.com/hyvasslli/AdRules/edit/main/Direct.list)。广告只编辑 [Ad.list](https://github.com/hyvasslli/AdRules/edit/main/Ad.list)，每行一条，提交到 main。支持 host、host-suffix、host-keyword、host-wildcard，策略固定为 reject。以 # 开头的行为注释。公开文件请勿写入节点、密钥或私人配置。

[GitHub Actions](https://github.com/hyvasslli/AdRules/actions/workflows/sync.yml) 自动生成 [HyAds.list](HyAds.list)、[HyAds.yaml](HyAds.yaml)、[Direct.yaml](Direct.yaml) 和 [Ad.yaml](Ad.yaml)。转换失败时检查失败日志并修正源文件，Clash 订阅仍使用上次成功版本。客户端按示例每天检查更新，也可在工作流完成后手动刷新。

本地运行 `python3 build.py` 可预检并生成规则，无第三方依赖。

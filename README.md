# AdRules

个人广告与追踪拦截规则，覆盖红果短剧、字节系、第三方广告联盟、Adjust、航旅纵横及微信广告。规则对所有应用生效。商品图片、视频和归因跳转可能受影响，遇到误拦可先暂停该订阅排查。

## Quantumult X

在已有的 `[filter_remote]` 下添加一行。开启插入资源，使广告规则优先于本地国内媒体、直连和兜底规则。已有更高优先级的例外时先检查冲突。

```ini
https://raw.githubusercontent.com/hyvasslli/AdRules/main/Ad.list, tag=HyAds, force-policy=reject, inserted-resource=true, update-interval=86400, opt-parser=false, enabled=true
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
    url: https://raw.githubusercontent.com/hyvasslli/AdRules/main/Ad.yaml
    path: ./ruleset/HyAds.yaml
    interval: 86400

rules:
  - RULE-SET,HyAds,REJECT
```

## 更新

只编辑 [Ad.list](https://github.com/hyvasslli/AdRules/edit/main/Ad.list)，每行一条，提交到 main。支持 host、host-suffix、host-keyword、host-wildcard，策略固定为 reject。以 # 开头的行为注释。公开文件请勿写入节点、密钥或私人配置。

[GitHub Actions](https://github.com/hyvasslli/AdRules/actions/workflows/sync.yml) 自动生成 [Ad.yaml](Ad.yaml)。转换失败时检查失败日志并修正源文件，Clash 订阅仍使用上次成功版本。客户端按示例每天检查更新，也可在工作流完成后手动刷新。

本地运行 `python3 build.py` 可预检并生成规则，无第三方依赖。

# surge-geosite

把 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community) 的每个分类转换成 Surge 的 DOMAIN-SET，每天更新一次，Surfboard 也能用；另有一份 Clash 的写法，给不支持 geosite 的旧内核用。每个分类还有一张图标，可以给策略组用。

## 用法

```ini
[Proxy Group]
Netflix = select, Proxy, DIRECT, icon-url=https://cdn.jsdelivr.net/gh/totoqb/surge-geosite@release/icons/netflix.png

[Rule]
DOMAIN-SET,https://cdn.jsdelivr.net/gh/totoqb/surge-geosite@release/netflix.txt,Netflix
```

```yaml
rule-providers:
  netflix:
    type: http
    behavior: domain
    url: https://cdn.jsdelivr.net/gh/totoqb/surge-geosite@release/clash/netflix.yaml
    path: ./ruleset/netflix.yaml
    interval: 86400
```

文件名就是分类名，全部分类见 [release 分支](https://github.com/totoqb/surge-geosite/tree/release)，图标见 [icons](icons)。

## 说明

- 数据取自 v2fly 每次发布附带的 `dlc.dat_plain.yml`，只换写法，不增减域名。
- 这两种格式都不能写正则，上游的正则规则（约 400 条）没有收录。
- `icons.tar.gz` 是全部图标打成的一个包，不想让页面直接访问 jsDelivr 时可以下载到自己的服务器。
- 另外发布两份给程序用的 JSON：`categories.json` 是每个分类的规则数、代表域名和包含它的更大的分类，`domains.json` 是每个域名在哪些分类里。范围太大的 `cn`、`private`、`geolocation-*`、`tld-*` 不在 `categories.json` 里。
- 域名列表的版权归 v2fly/domain-list-community 的贡献者所有，按 MIT 许可分发。
- 图标都是 144×144 的 PNG，每个分类一张，文件名和分类名相同；`proxy`、`auto`、`global`、`final`、`china` 是给通用策略组用的。上游新加的分类先用拼图代替。
- 图标取自各网站自己的图标，以及 [Koolson/Qure](https://github.com/Koolson/Qure)、[homarr-labs/dashboard-icons](https://github.com/homarr-labs/dashboard-icons)、[Vbaethon/HOMOMIX](https://github.com/Vbaethon/HOMOMIX)、[lige47/lige_icon](https://github.com/lige47/lige_icon)、[simple-icons](https://github.com/simple-icons/simple-icons)、[Tabler Icons](https://github.com/tabler/tabler-icons)，商标归各自的公司所有。

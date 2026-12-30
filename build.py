"""把 v2fly 的 dlc.dat_plain.yml 转换成要发布的文件，放在 out/ 下：

分类.txt         Surge 的 DOMAIN-SET，一行一个域名，前面带点的连同子域名
clash/分类.yaml  同样的域名，Clash 的 rule-provider（behavior: domain）
categories.json  分类 => 规则数 count、代表域名 domain、包含它的更大的分类 in
domains.json     域名（写法和 DOMAIN-SET 一样）=> 在哪些分类里，范围太大的分类也算
icons/分类.png   还没有图标的分类用拼图
icons.tar.gz     全部图标打成一个包
"""

import json
import re
import shutil
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path("out")

# 范围太大，不写进 categories.json
TOO_LARGE = re.compile(r"private|cn|geolocation-.+|tld-.+")

# 一个分类有这么多在另一个分类里，就算包含在它里面
CONTAINED = 0.6


def read(path):
    """分类 => 规则。域名的写法和 DOMAIN-SET 一样，正则和关键词前面加 ~"""
    prefix = {"domain": ".", "full": ""}
    lists = {}
    for line in Path(path).read_text().splitlines():
        if match := re.fullmatch(r'  - name: "?(.+?)"?', line):
            rules = lists[match[1].lower()] = {}
        elif match := re.fullmatch(r'      - "(\w+):(.+?)(:@.+)?"', line):
            rules[prefix.get(match[1], "~") + match[2]] = True
    return {name: list(rules) for name, rules in lists.items()}


def main_domain(name, rules):
    """代表域名：和分类同名的优先，其次最短的"""
    domains = [rule[1:] for rule in rules if rule.startswith(".")]

    def order(domain):
        return domain != f"{name}.com", not domain.startswith(f"{name}."), len(domain)

    return min(domains, key=order, default=None)


def index(lists):
    """规则 => 在哪些分类里"""
    members = defaultdict(list)
    for name, rules in lists.items():
        for rule in rules:
            members[rule].append(name)
    return members


def describe(lists):
    """categories.json 的内容"""
    shared = defaultdict(Counter)
    for names in index(lists).values():
        for name in names:
            shared[name].update(names)

    categories = {}
    for name, rules in lists.items():
        size = len(rules)
        categories[name] = {
            "count": size,
            "domain": main_domain(name, rules),
            "in": [
                other
                for other, count in shared[name].items()
                if len(lists[other]) > size and count >= size * CONTAINED
            ],
        }
    return categories


def write_json(name, data):
    (OUT / name).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))


lists = read("dlc.dat_plain.yml")
shutil.copytree("icons", OUT / "icons")
(OUT / "clash").mkdir()
for name, rules in lists.items():
    domains = [rule for rule in rules if not rule.startswith("~")]
    if domains:
        (OUT / f"{name}.txt").write_text("\n".join(domains) + "\n")
        clash = [f"  - '{'+' if domain.startswith('.') else ''}{domain}'\n" for domain in domains]
        (OUT / "clash" / f"{name}.yaml").write_text("payload:\n" + "".join(clash))
    icon = OUT / "icons" / f"{name}.png"
    if not icon.exists():
        shutil.copy("icons/puzzle.png", icon)

categories = describe({name: rules for name, rules in lists.items() if not TOO_LARGE.fullmatch(name)})
domains = {rule: names for rule, names in index(lists).items() if not rule.startswith("~")}
write_json("categories.json", categories)
write_json("domains.json", domains)
with tarfile.open(OUT / "icons.tar.gz", "w:gz") as archive:
    for icon in sorted((OUT / "icons").iterdir()):
        archive.add(icon, icon.name)

# 上游格式变了就在这里停下，不发布
assert len(categories) > 1000 and ".google.com" in lists["google"] and ".cn" in lists["cn"]
print(f"{len(lists)} 个分类，{len(domains)} 个域名")

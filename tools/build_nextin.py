#!/usr/bin/env python3
"""生成甲骨文节点用的 Clash Mi 覆写 configs/oracle.js 与它引用的规则集 rules/tokyo/*.list（需要 PyYAML）。

先把 modules/personal.module 的分组与规则并入 Nextin Hub 生成的 mihomo 模板：个人规则插在私有 IP 之后、广告拦截之前，
与 Shadowrocket 里模块规则先于配置规则的顺序一致。再把合并结果改写成甲骨文版：代理分组合并成「🚀 节点选择」「🇺🇸 美国」
「🛡️ 故障转移」三个，AI 与美国账户类服务走美国组，其余走「🚀 节点选择」；个人规则与国内 IP 段移进规则集，按 raw 链接下载；
兜底走代理，之前先按国内域名、再按解析出的国内 IP 直连；只拒绝走代理的 QUIC，直连的照常放行。
规则集名与目录沿用早先东京住宅 IP 版的 tokyo 前缀，设备上的覆写按这些链接下载，改名会让旧覆写一时找不到规则集。

用法：python3 tools/build_nextin.py [模板文件或 URL]，不带参数时按 tools/nextin.url 里的地址重新下载模板。
"""
import json
import pathlib
import re
import sys
import urllib.request

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODULE = ROOT / "modules" / "personal.module"
URL_FILE = ROOT / "tools" / "nextin.url"
TOKYO_RULES = ROOT / "rules" / "tokyo"
RAW = "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/"

# 广告拦截之前插入个人规则
RULES_ANCHOR = "  # 广告拦截 · Nextin bundled MRS\n"
GROUPS_ANCHOR = "\nrules:\n"
# 模板的国内 IP 规则都带 no-resolve，按域名发起的请求匹配不上，B 站接口这类国内域名会落到 MATCH 走代理；
# 在 MATCH 之前补一条国内域名直连，排在被墙名单之后，境外域名不受影响；MATCH 本身已是 DIRECT 时这条多余，不加
CN_DIRECT = '  # 国内域名直连（个人追加）\n  - "GEOSITE,cn,DIRECT"\n'
MATCH_RE = re.compile(r'^  - "MATCH,([^"]*)"\n', re.M)
# 这几段交给模板自带的 OpenAI、Anthropic、Gemini 分组处理，速度与纯 Nextin 模板一致；模板的 OpenAI 分组在 tools/nextin.url 里设成了日本节点
# 值为 None 表示整段不搬；Claude 段只去掉主站两条，其余见下方 FOLLOW_GEOSITE
SKIP_RULES = {
    "Claude": {"DOMAIN-KEYWORD,claude,US", "DOMAIN-SUFFIX,anthropic.com,US"},
    "OpenAI": None,
    "Gemini": None,
}
# 这些分段里剩下的规则改指模板里某条 GEOSITE 规则的目标分组：Claude 的人机验证、statsig 与遥测风控要与主站同一出口，
# 所以跟随模板的 Anthropic 分组；分组名从模板读取，Nextin 改名也不受影响
FOLLOW_GEOSITE = {"Claude": "anthropic"}

# 甲骨文版的三个分组，节点由 ORACLE_MAIN 按配置里的节点名现填。原先指向各地区分组的规则都改指「🚀 节点选择」（默认先日本），
# 下面列出的改指「🇺🇸 美国」（只用美国节点）
TOKYO_PROXY = "🚀 节点选择"
INFO_NODES = "(?i)(剩余|流量|套餐|到期|重置|官网|Traffic|Expire)"
TOKYO_US = "🇺🇸 美国"
# 这些个人规则分段走美国：AI 服务，以及按账号所在地钉在美国的希尔顿、美国金融与运营商、TopCashback、返利联盟跳转、Trip.com 与 OKX。
# Siri、Apple TV+、X、交易所等其余分段走日本
TOKYO_US_SECTIONS = {"Meta AI", "Claude", "Grok", "希尔顿", "Kraken", "Kalshi", "Equifax", "Credit Karma", "美国金融与运营商", "TopCashback", "联盟平台跳转（返利）", "Trip.com", "OKX", "第三方验证/风控 SDK（OKX 活动期间抓到，与 OKX 同走美国出口）"}
# 模板里这几条 GEOSITE 规则也走美国：OpenAI、Anthropic、Google Gemini 与 AI 平台合集，AI 全部从美国出去
TOKYO_US_GEOSITES = {"openai", "anthropic", "google-gemini", "category-ai-!cn"}
TOKYO_GROUPS = f"""proxy-groups:
  - name: "{TOKYO_PROXY}"
    type: select
    proxies: []
  - name: "{TOKYO_US}"
    type: select
    proxies: []
  - name: "🛡️ 故障转移"
    type: fallback
    url: "https://www.gstatic.com/generate_204"
    interval: 300
    proxies: []
"""
BUILTIN = {"DIRECT", "REJECT", "REJECT-DROP", "PASS"}
# 兜底走代理：只把明确命中 GEOSITE,cn 的国内域名直连，不再追加不带 no-resolve 的国内 IP 规则，避免未命中的境外域名触发本地国内 DNS 解析或被错误归到直连；
# 最后补一条 MATCH,REJECT 作为 UDP 不支持时的防回落兜底，避免 mihomo 在代理不支持 UDP 时退回 DIRECT
TOKYO_TAIL = f"""  # 兜底 · 个人追加：国内域名直连，其余走代理；末尾补 MATCH,REJECT 防止 UDP 退回 DIRECT
  - "GEOSITE,cn,DIRECT"
  - "MATCH,{TOKYO_PROXY}"
  - "MATCH,REJECT"
"""
# 常改的个人规则与庞大的国内 IP 段放进 rules/tokyo/ 下的规则集，由 mihomo 按 raw 链接定时下载，
# 覆写本身只剩分组与规则骨架，改了 personal.module 合并后设备上自动更新
# 个人规则按策略拆成四个规则集，依次匹配拒绝、直连、美国、日本；模块里直连与拒绝的条目本来就写在同类代理条目之前，顺序不受影响
# 美国排在日本之前：两边的关键字规则若同时命中某个域名，宁可让账号类请求走美国，也不让它从日本登录
TOKYO_SETS = {"REJECT": "reject", "DIRECT": "direct", TOKYO_US: "us", TOKYO_PROXY: "proxy"}
# 走代理的 QUIC（UDP 443）一律拒绝，App 立即改用 TCP；直连的照常放行。节点协议都跑在 TCP 上，QUIC 只能装进 TCP 隧道，
# 既丢了自身抗丢包的优势，又要与外层 TCP 的重传、拥塞控制叠加，10 月 26 日 MEXC 的卡顿即由此而来。
# 每条指向代理分组的规则前插一条条件相同、只多 UDP 443 的拒绝规则，MATCH 前插一条只看 UDP 443 的，直连规则不受影响
QUIC = "(NETWORK,UDP),(DST-PORT,443)"
# 下载规则集也走代理：raw.githubusercontent.com 在国内直连经常不通
TOKYO_PROVIDER = """  {name}:
    type: http
    behavior: {behavior}
    format: text
    url: "{url}"
    path: ./rules/{path_name}
    interval: {interval}
    proxy: "{proxy}"
"""
# 甲骨文版：配置是本机的 mihomo 文件，里面有「甲骨文日本」「甲骨文美国」两个 VLESS 节点（凭据不进仓库）。
# 走「🇺🇸 美国」的 AI 与美国账户类规则只用名字带「美国」的节点，美国不通就断连，不换日本也不直连；其余走「🚀 节点选择」，默认经「🛡️ 故障转移」
# 先用名字带「日本」的节点，日本不通才换美国。美国组不拿日本兜底，免得 AI 与美国账户类服务从日本出去触发风控。分组里的节点由脚本按配置里的节点名现填；没有美国节点时美国组只放 REJECT
ORACLE_JS = ROOT / "configs" / "oracle.js"
# 统一替换为防泄露的 DNS 配置：默认走经代理的境外 DoH，仅将国内域名与 Apple 推送直连解析，
# 并把代理规则集、AI/GFW 分类及重叠域名显式指回境外 DoH；开启 direct-nameserver-follow-policy 保护私有域名，关闭 dns.ipv6，移除 +.stun.*.*
ORACLE_DNS = {
    "enable": True,
    "ipv6": False,
    "enhanced-mode": "fake-ip",
    "respect-rules": True,
    "direct-nameserver-follow-policy": True,
    "fake-ip-range": "198.18.0.1/16",
    "fake-ip-filter": ["*.lan", "*.local", "+.msftconnecttest.com", "+.msftncsi.com", "time.*.com", "+.ntp.org", "+.push.apple.com"],
    "nameserver": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
    "nameserver-policy": {
        "geosite:private": ["system"],
        "+.ess.apple.com": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.imessage.apple.com": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.interactivebrokers.hk": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.ibkr.com.cn": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.geetest.com": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.turingfraud.net": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.trip.com": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.oracle.com": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "rule-set:tokyo-us": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "rule-set:tokyo-proxy": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "geosite:openai": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "geosite:anthropic": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "geosite:google-gemini": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "geosite:category-ai-!cn": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "geosite:gfw": ["https://1.1.1.1/dns-query", "https://8.8.8.8/dns-query"],
        "+.push.apple.com": ["https://223.5.5.5/dns-query", "https://1.12.12.12/dns-query"],
        "geosite:cn": ["https://223.5.5.5/dns-query", "https://1.12.12.12/dns-query"],
    },
    "direct-nameserver": ["https://223.5.5.5/dns-query", "https://1.12.12.12/dns-query"],
    "proxy-server-nameserver": ["https://223.5.5.5/dns-query", "https://1.12.12.12/dns-query"],
    "default-nameserver": ["https://223.5.5.5/dns-query", "https://1.12.12.12/dns-query"],
}
# 去掉易误伤或可全球路由的特殊地址直连：172.16.0.0/12（iOS 曾抢先命中）、NAT64 前缀（64:ff9b），
# 以及含全球可达地址的特殊保留段（192.0.0.0/24、192.31.196.0/24、192.52.193.0/24、192.88.99.0/24、2001::/23、2620:4f:8000::/48）
ORACLE_DROPS = {
    "IP-CIDR,172.16.0.0/12,DIRECT,no-resolve",
    "IP-CIDR,192.0.0.0/24,DIRECT,no-resolve",
    "IP-CIDR,192.31.196.0/24,DIRECT,no-resolve",
    "IP-CIDR,192.52.193.0/24,DIRECT,no-resolve",
    "IP-CIDR,192.88.99.0/24,DIRECT,no-resolve",
    "IP-CIDR6,64:ff9b::/96,DIRECT,no-resolve",
    "IP-CIDR6,64:ff9b:1::/48,DIRECT,no-resolve",
    "IP-CIDR6,2001::/23,DIRECT,no-resolve",
    "IP-CIDR6,2620:4f:8000::/48,DIRECT,no-resolve",
}
# 两个甲骨文节点各有一个流量页面，节点上的 Xray 把 stats.<节点>.node 转给本机的页面服务，所以必须经对应的节点访问，
# 不能跟着「🚀 节点选择」走。这两条排在所有规则之前；配置里没有同名节点时不加，免得内核因找不到节点拒绝加载
ORACLE_STATS = {"stats.jp.node": "甲骨文日本", "stats.us.node": "甲骨文美国"}
ORACLE_JP = "(日本|东京|東京)"
ORACLE_US = "(美国|美國)"
ORACLE_FALLBACK = "🛡️ 故障转移"
ORACLE_MAIN = f"""var DNS = {json.dumps(ORACLE_DNS, ensure_ascii=False, indent=2)};

var STATS_NODES = {json.dumps(ORACLE_STATS, ensure_ascii=False, indent=2)};

var JP_NAME = /{ORACLE_JP}/;
var US_NAME = /{ORACLE_US}/;
var INFO_NODES = /{INFO_NODES[4:]}/i;
var TOKYO_PROXY = "{TOKYO_PROXY}";
var TOKYO_US = "{TOKYO_US}";
var FALLBACK = "{ORACLE_FALLBACK}";

function main(config) {{
  var providers = {{}};
  for (var name in RULE_PROVIDERS) providers[name] = RULE_PROVIDERS[name];
  config["mode"] = "rule";
  config["dns"] = DNS;
  // 清理原始 proxies：剔除空元素、type: direct 节点及内置保留名节点，避免保留在配置里或触发解析异常
  var proxies = (config["proxies"] || []).filter(function (p) {{
    if (!p || typeof p !== "object" || !p.name) return false;
    if (String(p.type || "").toLowerCase() === "direct") return false;
    var upper = String(p.name).toUpperCase();
    return upper !== "DIRECT" && upper !== "REJECT" && upper !== "REJECT-DROP" && upper !== "PASS";
  }});
  config["proxies"] = proxies;
  // 按节点名分出日本与美国；故障转移的顺序是日本、美国、其余节点；无可用节点时一律 REJECT，绝不退回 DIRECT
  var names = proxies.map(function (p) {{ return p.name; }}).filter(function (n) {{ return !INFO_NODES.test(n); }});
  var jp = names.filter(function (n) {{ return JP_NAME.test(n); }});
  var us = names.filter(function (n) {{ return US_NAME.test(n) && jp.indexOf(n) < 0; }});
  var rest = names.filter(function (n) {{ return jp.indexOf(n) < 0 && us.indexOf(n) < 0; }});
  var all = jp.concat(us, rest);
  var groups = JSON.parse(JSON.stringify(PROXY_GROUPS));
  var rules = RULES;
  groups.forEach(function (g) {{
    if (g.name === TOKYO_PROXY) g.proxies = all.length ? [FALLBACK].concat(all) : ["REJECT"];
    if (g.name === FALLBACK) g.proxies = all.length ? all : ["REJECT"];
    // 美国组只放美国节点：美国不通时这些连接直接失败，不换日本也不直连；配置里没有美国节点时只放 REJECT
    if (g.name === TOKYO_US) g.proxies = us.length ? us : ["REJECT"];
  }});
  var stats = [];
  for (var host in STATS_NODES) {{
    if (names.indexOf(STATS_NODES[host]) >= 0) {{
      stats.push("DOMAIN," + host + "," + STATS_NODES[host]);
      stats.push("AND,((NETWORK,UDP),(DOMAIN," + host + ")),REJECT");
    }}
  }}
  config["proxy-groups"] = groups;
  config["rule-providers"] = providers;
  config["rules"] = stats.concat(rules);
  return config;
}}
"""


def load_template(src):
    if src.startswith("http"):
        # Nextin Hub 会拒绝 Python 默认的 User-Agent（403），这里换成 curl 的
        req = urllib.request.Request(src, headers={"User-Agent": "curl/8.5.0"})
        with urllib.request.urlopen(req) as resp:
            return resp.read().decode("utf-8")
    return pathlib.Path(src).read_text(encoding="utf-8")


def sections(text):
    """按 [Section] 切分模块，返回 {名称: 行列表}。"""
    out, name = {}, None
    for line in text.splitlines():
        m = re.fullmatch(r"\[(.+)\]", line.strip())
        if m:
            name = m.group(1)
            out[name] = []
        elif name:
            out[name].append(line)
    return out


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def convert_group(line):
    name, rest = [x.strip() for x in line.split("=", 1)]
    params = [p.strip() for p in rest.split(",")]
    gtype = params[0]
    opts = dict(p.split(" = ", 1) for p in params[1:])
    regex = opts["policy-regex-filter"]
    # mihomo 用 Go 的正则，不支持否定前瞻：把 ^(?!.*(排除)).*(匹配) 拆成 filter 与 exclude-filter
    m = re.fullmatch(r"\(\?i\)\^\(\?!\.\*\((.+?)\)\)\.\*\((.+)\)", regex)
    if m:
        include, exclude = f"(?i)({m.group(2)})", f"(?i)({m.group(1)})"
    else:
        include, exclude = regex, None
    if "(?!" in include:
        raise SystemExit(f"无法转换的正则：{regex}")
    out = [f"  - name: {q(name)}", f"    type: {gtype}", "    include-all-proxies: true", f"    filter: {q(include)}"]
    if exclude:
        out.append(f"    exclude-filter: {q(exclude)}")
    if gtype in ("url-test", "fallback"):
        out.append(f"    url: {q(opts['url'])}")
        out.append(f"    interval: {opts['interval']}")
        if "tolerance" in opts:
            out.append(f"    tolerance: {opts['tolerance']}")
        out.append(f"    timeout: {int(opts.get('timeout', '5')) * 1000}")
    return name, out


def tokyo(body):
    """把合并后的配置改成甲骨文版的骨架，返回 (配置正文, {规则集文件名: 内容})。

    代理组换成 TOKYO_GROUPS；内置策略（DIRECT、REJECT 等）不动，指向代理分组的规则按 TOKYO_US_SECTIONS 与 TOKYO_US_GEOSITES
    改指 TOKYO_US，其余改指 TOKYO_PROXY。个人规则与国内 IP 段移进规则集，原位置换成 RULE-SET。
    模板的 MATCH 换成 TOKYO_TAIL；模板兜底指向代理时 body 里已有的那条 GEOSITE,cn 一并去掉，免得重复。
    """
    start, end = body.index("\nproxy-groups:\n") + 1, body.index(GROUPS_ANCHOR)
    groups = set(re.findall(r'^  - name: "(.+)"$', body[start:end], re.M))
    personal = {k: [] for k in TOKYO_SETS}
    cn_ip, out, section, us_seen = [], [], None, set()
    for line in body[end:].splitlines(keepends=True):
        if line in CN_DIRECT.splitlines(keepends=True):
            continue
        if MATCH_RE.fullmatch(line):
            out.append(TOKYO_TAIL)
            continue
        m = re.match(r"  # (.+)", line)
        if m:
            name = m.group(1)
            section = name.split(" · ", 1)[1] if name.startswith("个人规则 · ") else None
            if section and not any(personal.values()):
                out.append("  # 个人规则 · 依次匹配拒绝、固化 Apple 推送直连与 iMessage 代理、直连、美国、日本规则集，内容见 rules/tokyo/\n")
                out.append(f"  - {q('RULE-SET,tokyo-reject,REJECT')}\n")
                out.append(f"  - {q('DOMAIN-SUFFIX,push.apple.com,DIRECT')}\n")
                out.append(f"  - {q(f'DOMAIN-SUFFIX,ess.apple.com,{TOKYO_PROXY}')}\n")
                out.append(f"  - {q(f'DOMAIN-SUFFIX,imessage.apple.com,{TOKYO_PROXY}')}\n")
                out += [f"  - {q(f'RULE-SET,tokyo-{v},{k}')}\n" for k, v in TOKYO_SETS.items() if k != "REJECT"]
            if name.startswith("中国 IP"):
                out.append("  # 中国 IP · 规则集 rules/tokyo/cn-ip.list\n")
                out.append(f"  - {q('RULE-SET,tokyo-cn-ip,DIRECT,no-resolve')}\n")
            if section or name.startswith("中国 IP"):
                continue
        m = re.fullmatch(r'  - "(.+)"\n?', line)
        if m:
            parts = m.group(1).split(",")
            # MATCH 只有两段，策略在第二段；其余规则在第三段
            i = 1 if parts[0] == "MATCH" else 2
            if parts[i] not in BUILTIN:
                if parts[i] not in groups:
                    raise SystemExit(f"规则引用了未定义的分组：{parts[i]}")
                us = section in TOKYO_US_SECTIONS if section else parts[0] == "GEOSITE" and parts[1] in TOKYO_US_GEOSITES
                if us:
                    us_seen.add(section or parts[1])
                parts[i] = TOKYO_US if us else TOKYO_PROXY
            if section:
                target = parts.pop(i)
                personal[target].append(",".join(parts))
                continue
            if out[-1].startswith("  - \"RULE-SET,tokyo-cn-ip,"):
                if parts[2] != "DIRECT" or parts[0] not in ("IP-CIDR", "IP-CIDR6"):
                    raise SystemExit(f"国内 IP 段里出现了意外的规则：{m.group(1)}")
                cn_ip.append(parts[1])
                continue
            line = f"  - {q(','.join(parts))}\n"
        out.append(line)
    if not cn_ip:
        raise SystemExit("模板里找不到中国 IP 段")
    if TOKYO_TAIL not in out:
        raise SystemExit("模板里找不到 MATCH 规则")
    # 分段或模板规则改了名，对应规则会悄悄落到「🚀 节点选择」，这里直接报错
    missing = (TOKYO_US_SECTIONS | TOKYO_US_GEOSITES) - us_seen
    if missing:
        raise SystemExit(f"找不到要走美国的分段或模板规则：{missing}")

    # 把 GEOSITE,gfw 提到 RULE-SET,tokyo-cn-ip 之前，防止已带国内真实目标 IP 的 GFW 域名提前直连
    cn_idx = next((idx for idx, item in enumerate(out) if item.startswith('  - "RULE-SET,tokyo-cn-ip,')), None)
    gfw_idx = next((idx for idx, item in enumerate(out) if item.startswith('  - "GEOSITE,gfw,')), None)
    if cn_idx is not None and gfw_idx is not None and gfw_idx > cn_idx:
        gfw_line = out.pop(gfw_idx)
        out.insert(cn_idx, gfw_line)

    lists = {f"{v}.list": personal[k] for k, v in TOKYO_SETS.items()}
    lists["cn-ip.list"] = cn_ip
    def fmt_provider(f):
        block = TOKYO_PROVIDER.format(
            name=f"tokyo-{f[:-5]}",
            behavior="ipcidr" if f == "cn-ip.list" else "classical",
            url=f"{RAW}rules/tokyo/{f}",
            path_name="tokyo-direct-v2.list" if f == "direct.list" else f"tokyo-{f}",
            # 个人规则改得勤，每小时检查一次；国内 IP 段一天一次
            interval=86400 if f == "cn-ip.list" else 3600,
            proxy=TOKYO_PROXY,
        )
        if f in ("us.list", "proxy.list") and lists[f]:
            block += "    payload:\n" + "".join(f"      - {q(r)}\n" for r in lists[f])
        return block
    providers = "rule-providers:\n" + "".join(fmt_provider(f) for f in lists)
    return body[:start] + TOKYO_GROUPS + "\n" + providers + reject_proxied_quic(out), lists


def reject_proxied_quic(lines):
    """在每条指向代理分组的规则前插拒绝 QUIC 的 AND 规则，并在非 MATCH 代理规则后插同条件 UDP REJECT 防提前回落 DIRECT。"""
    out = []
    # TOKYO_TAIL 等是多行的整块，先拆成单行
    for line in "".join(lines).splitlines(keepends=True):
        m = re.fullmatch(r'  - "(.+)"\n?', line)
        udp_guard = None
        if m:
            parts = m.group(1).split(",")
            i = 1 if parts[0] == "MATCH" else 2
            if parts[i] not in BUILTIN:
                # 逻辑规则与带 no-resolve 等参数的规则套进 AND 需另行处理，目前没有，出现时直接报错
                if parts[0] in ("AND", "OR", "NOT") or len(parts) != i + 1:
                    raise SystemExit(f"无法为这条规则插入 QUIC 拒绝：{m.group(1)}")
                cond = QUIC if parts[0] == "MATCH" else f"{QUIC},({','.join(parts[:2])})"
                out.append(f"  - {q(f'AND,({cond}),REJECT')}\n")
                if parts[0] != "MATCH":
                    udp_guard = f"  - {q(f'AND,((NETWORK,UDP),({parts[0]},{parts[1]})),REJECT')}\n"
        out.append(line)
        if udp_guard:
            out.append(udp_guard)
    return "".join(out)


def render_oracle(text):
    """构建并校验 oracle.js 文本：分组里的节点由覆写按配置里的节点名现填，私有 IP 段去掉 ORACLE_DROPS。"""
    conf = yaml.safe_load(text)
    groups = conf["proxy-groups"]
    if [g["name"] for g in groups] != [TOKYO_PROXY, TOKYO_US, ORACLE_FALLBACK]:
        raise SystemExit("分组与预期不符，oracle.js 没有生成")
    providers = conf["rule-providers"]
    rules = [r for r in conf["rules"] if r not in ORACLE_DROPS]
    if not any(r.endswith("," + TOKYO_US) for r in rules):
        raise SystemExit("没有走美国组的规则，oracle.js 没有生成")
    intro = [
        "本文件由 tools/build_nextin.py 生成，不要手工编辑。",
        "甲骨文节点配置用的覆写：美国规则只走名字带「美国」的节点，不通就断连，不换日本也不直连；其余先走日本、不通再换美国，空节点一律 REJECT。",
        "订阅里的节点原样保留，分组、规则集、规则与 DNS 统一替换为防泄露配置。规则集由内核按链接定时下载。",
    ]
    js = (
        "".join(f"// {line}\n" for line in intro)
        + "var PROXY_GROUPS = " + json.dumps(groups, ensure_ascii=False, indent=2) + ";\n\n"
        + "var RULE_PROVIDERS = " + json.dumps(providers, ensure_ascii=False, indent=2) + ";\n\n"
        + "var RULES = [\n" + ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in rules) + "\n];\n\n"
        + ORACLE_MAIN
    )
    return js, len(groups), len(rules)

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else URL_FILE.read_text().strip()
    template = load_template(src)
    mod = sections(MODULE.read_text(encoding="utf-8"))

    template_groups = set(re.findall(r'^  - name: "(.+)"$', template, re.M))
    rule_lines, used, title, skip, follow = [], set(), None, set(), None
    for line in mod["Rule"]:
        s = line.strip()
        if not s:
            continue
        if s.startswith("#"):
            # 只保留分段标题，作为 YAML 注释；没有规则的分段不输出标题
            if s.startswith("# ——"):
                name = s.strip("# —").strip()
                skip = SKIP_RULES.get(name, set())
                follow = None
                if name in FOLLOW_GEOSITE:
                    m = re.search(rf'^  - "GEOSITE,{re.escape(FOLLOW_GEOSITE[name])},(.+)"$', template, re.M)
                    if not m:
                        raise SystemExit(f"模板里找不到 GEOSITE,{FOLLOW_GEOSITE[name]} 规则")
                    follow = m.group(1)
                title = f"  # 个人规则 · {name}"
            continue
        if skip is None or s in skip:
            continue
        # QUIC 相关的 AND 规则不搬：Nextin 模板本身不拦 QUIC，Claude 的放行例外也就无需存在
        if s.startswith("AND,") and "DST-PORT,443" in s:
            continue
        # 各类规则的策略都在第三个字段（IP-CIDR 之后还跟着 no-resolve）
        if follow:
            parts = s.split(",")
            parts[2] = follow
            s = ",".join(parts)
        used.add(s.split(",")[2])
        if title:
            rule_lines.append(title)
            title = None
        rule_lines.append(f"  - {q(s)}")

    group_lines = []
    for line in mod["Proxy Group"]:
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        name, out = convert_group(s)
        # 没有任何规则引用的分组不搬，避免多出空置分组
        if name in used:
            group_lines += out + [""]

    builtin = {"DIRECT", "REJECT"}
    names = {re.match(r'  - name: "(.+)"', l).group(1) for l in group_lines if l.startswith("  - name:")}
    missing = used - builtin - names - template_groups
    if missing:
        raise SystemExit(f"规则引用了未定义的分组：{missing}")

    assert template.count(RULES_ANCHOR) == 1 and template.count(GROUPS_ANCHOR) == 1
    assert len(MATCH_RE.findall(template)) == 1
    match_direct = MATCH_RE.search(template).group(1) == "DIRECT"
    body = template.replace(GROUPS_ANCHOR, "\n" + "\n".join(group_lines).rstrip("\n") + "\n" + GROUPS_ANCHOR, 1)
    body = body.replace(RULES_ANCHOR, "\n".join(rule_lines) + "\n" + RULES_ANCHOR, 1)
    if not match_direct:
        body = MATCH_RE.sub(lambda m: CN_DIRECT + m.group(0), body, count=1)
    print(f"merged {len(names)} groups, {sum(1 for l in rule_lines if l.startswith('  - '))} rules into the template")
    oracle_body, lists = tokyo(body)
    js, n_groups, n_rules = render_oracle(oracle_body)
    TOKYO_RULES.mkdir(exist_ok=True)
    for name, lines in lists.items():
        (TOKYO_RULES / name).write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
        print(f"wrote {(TOKYO_RULES / name).relative_to(ROOT)}: {len(lines)} rules")
    ORACLE_JS.write_text(js, encoding="utf-8")
    print(f"wrote {ORACLE_JS.relative_to(ROOT)}: {n_groups} groups, {n_rules} rules")

if __name__ == "__main__":
    main()

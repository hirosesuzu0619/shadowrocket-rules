// 本文件由 tools/build_nextin.py 生成，不要手工编辑。
// 甲骨文节点配置用的覆写：美国规则只走名字带「美国」的节点，不通就断连，不换日本也不直连；其余先走日本、不通再换美国，空节点一律 REJECT。
// 订阅里的节点原样保留，分组、规则集、规则与 DNS 统一替换为防泄露配置。规则集由内核按链接定时下载。
var PROXY_GROUPS = [
  {
    "name": "🚀 节点选择",
    "type": "select",
    "proxies": []
  },
  {
    "name": "🇺🇸 美国",
    "type": "select",
    "proxies": []
  },
  {
    "name": "🛡️ 故障转移",
    "type": "fallback",
    "url": "https://www.gstatic.com/generate_204",
    "interval": 300,
    "proxies": []
  }
];

var RULE_PROVIDERS = {
  "tokyo-reject": {
    "type": "http",
    "behavior": "classical",
    "format": "text",
    "url": "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/rules/tokyo/reject.list",
    "path": "./rules/tokyo-reject.list",
    "interval": 3600,
    "proxy": "🚀 节点选择"
  },
  "tokyo-direct": {
    "type": "http",
    "behavior": "classical",
    "format": "text",
    "url": "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/rules/tokyo/direct.list",
    "path": "./rules/tokyo-direct-v2.list",
    "interval": 3600,
    "proxy": "🚀 节点选择"
  },
  "tokyo-us": {
    "type": "http",
    "behavior": "classical",
    "format": "text",
    "url": "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/rules/tokyo/us.list",
    "path": "./rules/tokyo-us.list",
    "interval": 3600,
    "proxy": "🚀 节点选择",
    "payload": [
      "DOMAIN-SUFFIX,meta.ai",
      "DOMAIN-SUFFIX,meta.com",
      "DOMAIN-SUFFIX,metaaivm.com",
      "DOMAIN-SUFFIX,metaaiusercontent.com",
      "DOMAIN-SUFFIX,llama.com",
      "DOMAIN-SUFFIX,atmeta.com",
      "DOMAIN,graph.facebook.com",
      "DOMAIN,challenges.cloudflare.com",
      "DOMAIN-SUFFIX,statsig.com",
      "DOMAIN-SUFFIX,statsigapi.net",
      "DOMAIN-SUFFIX,featureassets.org",
      "DOMAIN-SUFFIX,sentry.io",
      "DOMAIN-KEYWORD,datadoghq",
      "DOMAIN-SUFFIX,siftscience.com",
      "DOMAIN-SUFFIX,clau.de",
      "DOMAIN,api-iam.intercom.io",
      "DOMAIN,nexus-websocket-a.intercom.io",
      "DOMAIN,r.stripe.com",
      "DOMAIN,fcmtoken.googleapis.com",
      "DOMAIN-SUFFIX,hexagon-analytics.com",
      "DOMAIN-SUFFIX,hcaptcha.com",
      "DOMAIN-SUFFIX,grok.com",
      "DOMAIN-SUFFIX,x.ai",
      "DOMAIN-KEYWORD,okx.com",
      "DOMAIN-KEYWORD,okx-dns",
      "DOMAIN-SUFFIX,geetest.com",
      "DOMAIN-SUFFIX,cloudauth-device.aliyuncs.com",
      "DOMAIN-SUFFIX,hilton.com",
      "DOMAIN-SUFFIX,hilton.io",
      "DOMAIN-SUFFIX,hiltonapi.com",
      "DOMAIN,api-hilton.conductrics.net",
      "DOMAIN,cdn.clarip.com",
      "DOMAIN,apps.rokt-api.com",
      "DOMAIN-SUFFIX,kraken.com",
      "DOMAIN,kraken.zendesk.com",
      "DOMAIN-SUFFIX,kalshi.com",
      "DOMAIN-KEYWORD,kalshi",
      "DOMAIN-KEYWORD,equifax",
      "DOMAIN-KEYWORD,creditkarma",
      "DOMAIN-SUFFIX,ckassets.com",
      "DOMAIN-KEYWORD,schwab",
      "DOMAIN-SUFFIX,monarch.com",
      "DOMAIN-SUFFIX,kubera.com",
      "DOMAIN-SUFFIX,redpocket.com",
      "DOMAIN-SUFFIX,useorigin.com",
      "DOMAIN-SUFFIX,t-mobile.com",
      "DOMAIN-KEYWORD,topcashback",
      "DOMAIN-SUFFIX,tcb-cdn.com",
      "DOMAIN,app-2f29bdcb37191a00.mobileapi.usebutton.com",
      "DOMAIN-SUFFIX,linksynergy.com",
      "DOMAIN-SUFFIX,anrdoezrs.net",
      "DOMAIN-SUFFIX,dpbolvw.net",
      "DOMAIN-SUFFIX,jdoqocy.com",
      "DOMAIN-SUFFIX,kqzyfj.com",
      "DOMAIN-SUFFIX,tkqlhce.com",
      "DOMAIN-SUFFIX,qksrv.net",
      "DOMAIN-SUFFIX,emjcd.com",
      "DOMAIN-SUFFIX,apmebf.com",
      "DOMAIN-SUFFIX,ftjcfx.com",
      "DOMAIN-SUFFIX,lduhtrp.net",
      "DOMAIN-SUFFIX,awltovhc.com",
      "DOMAIN-SUFFIX,tqlkg.com",
      "DOMAIN-SUFFIX,sjv.io",
      "DOMAIN-SUFFIX,pxf.io",
      "DOMAIN-SUFFIX,ojrq.net",
      "DOMAIN-SUFFIX,7eer.net",
      "DOMAIN-SUFFIX,evyy.net",
      "DOMAIN-SUFFIX,impactradius-go.com",
      "DOMAIN-SUFFIX,awin1.com",
      "DOMAIN-SUFFIX,zenaps.com",
      "DOMAIN-SUFFIX,shareasale.com",
      "DOMAIN-SUFFIX,prf.hn",
      "DOMAIN-SUFFIX,pjtra.com",
      "DOMAIN-SUFFIX,pntra.com",
      "DOMAIN-SUFFIX,pntrac.com",
      "DOMAIN-SUFFIX,pntrs.com",
      "DOMAIN-SUFFIX,gopjn.com",
      "DOMAIN-SUFFIX,avantlink.com",
      "DOMAIN-SUFFIX,trip.com",
      "DOMAIN-SUFFIX,tripcdn.com",
      "DOMAIN,ubtlog.ctrip.com",
      "DOMAIN,m.ctrip.com",
      "DOMAIN,m.ctripins.com"
    ]
  },
  "tokyo-proxy": {
    "type": "http",
    "behavior": "classical",
    "format": "text",
    "url": "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/rules/tokyo/proxy.list",
    "path": "./rules/tokyo-proxy.list",
    "interval": 3600,
    "proxy": "🚀 节点选择",
    "payload": [
      "DOMAIN,guzzoni.apple.com",
      "DOMAIN,mask-api.fe.apple-dns.net",
      "DOMAIN,mask-api.icloud.com",
      "DOMAIN,mask-t.apple-dns.net",
      "DOMAIN,mask.apple-dns.net",
      "DOMAIN-SUFFIX,smoot.apple.com",
      "DOMAIN-SUFFIX,apple-relay.apple.com",
      "DOMAIN-SUFFIX,apple-relay.cloudflare.com",
      "DOMAIN-SUFFIX,apple-relay.fastly-edge.com",
      "DOMAIN-SUFFIX,apple-relay.mask.apple-dns.net",
      "DOMAIN-SUFFIX,cp4.cloudflare.com",
      "DOMAIN-SUFFIX,gspe1-ssl.ls.apple.com",
      "DOMAIN-SUFFIX,gateway.icloud.com",
      "DOMAIN-SUFFIX,ls.apple.com",
      "DOMAIN-SUFFIX,mask-h2.icloud.com",
      "DOMAIN-SUFFIX,mask.icloud.com",
      "DOMAIN-SUFFIX,apps.mzstatic.com",
      "DOMAIN-KEYWORD,siri",
      "DOMAIN-SUFFIX,tv.apple.com",
      "DOMAIN,tv.applemusic.com",
      "DOMAIN,uts-api.itunes.apple.com",
      "DOMAIN,play-edge.itunes.apple.com",
      "DOMAIN,np-edge.itunes.apple.com",
      "DOMAIN,hls.itunes.apple.com",
      "DOMAIN,hls-amt.itunes.apple.com",
      "DOMAIN,hls-svod.itunes.apple.com",
      "DOMAIN,hls-svod-aoc.itunes.apple.com",
      "DOMAIN-SUFFIX,videos.apple.com",
      "DOMAIN,cma2.itunes.apple.com",
      "DOMAIN,pd.itunes.apple.com",
      "DOMAIN,bookkeeper.itunes.apple.com",
      "DOMAIN-KEYWORD,-buy.itunes.apple.com",
      "DOMAIN,sportskit-api.cdn-apple.com",
      "DOMAIN-SUFFIX,mexc.com",
      "DOMAIN-SUFFIX,flytogarden.com",
      "DOMAIN-SUFFIX,hotbookzone.com",
      "DOMAIN-SUFFIX,greentreeone.com",
      "DOMAIN-SUFFIX,coldbookfly.ru",
      "DOMAIN-SUFFIX,dgshen.com",
      "DOMAIN-SUFFIX,gotoda.co",
      "DOMAIN-SUFFIX,engagelab.cc",
      "DOMAIN-SUFFIX,theengagelab.com",
      "DOMAIN-SUFFIX,engage7.com",
      "DOMAIN-SUFFIX,engageforce.net",
      "DOMAIN-SUFFIX,ecbsn.com",
      "DOMAIN-SUFFIX,appsflyersdk.com",
      "DOMAIN,s3-app-release.s3.ap-northeast-1.amazonaws.com",
      "DOMAIN-SUFFIX,app-analytics-services-att.com",
      "DOMAIN-SUFFIX,protectyouraccess.com",
      "IP-CIDR,119.13.110.238/32,no-resolve",
      "IP-CIDR,190.92.208.115/32,no-resolve",
      "DOMAIN-SUFFIX,mocortech.com",
      "DOMAIN,molor-app-logs-default.ap-southeast-1.log.aliyuncs.com",
      "DOMAIN,molor-app-performance-project.ap-southeast-1.log.aliyuncs.com",
      "DOMAIN-SUFFIX,turingfraud.net",
      "DOMAIN-SUFFIX,bybit.biz",
      "DOMAIN-SUFFIX,bybit.com",
      "DOMAIN-SUFFIX,bybitglobal.com",
      "DOMAIN-SUFFIX,bytick.com",
      "DOMAIN-SUFFIX,bycsi.com",
      "DOMAIN-KEYWORD,bybit",
      "DOMAIN-SUFFIX,byabcde.com",
      "DOMAIN-SUFFIX,bybdc6.com",
      "DOMAIN-SUFFIX,byd3c3.com",
      "DOMAIN-KEYWORD,byapps",
      "DOMAIN-SUFFIX,ethenapay-api.co",
      "DOMAIN-SUFFIX,x.com",
      "DOMAIN-SUFFIX,twitter.com",
      "DOMAIN-SUFFIX,twimg.com",
      "DOMAIN-SUFFIX,t.co",
      "DOMAIN-SUFFIX,wise.com",
      "DOMAIN-SUFFIX,n26.com",
      "DOMAIN-SUFFIX,tech26.de",
      "DOMAIN-KEYWORD,gekkard.com",
      "DOMAIN-SUFFIX,kastapi.com",
      "DOMAIN-KEYWORD,shopmoment",
      "DOMAIN-KEYWORD,ekubo",
      "DOMAIN-SUFFIX,vesu.xyz",
      "DOMAIN-SUFFIX,ready.co",
      "DOMAIN-SUFFIX,argent-api.com",
      "DOMAIN-SUFFIX,dune.com",
      "DOMAIN-SUFFIX,coca.xyz",
      "DOMAIN-KEYWORD,interactivebrokers",
      "DOMAIN-KEYWORD,ibkr",
      "DOMAIN-KEYWORD,oracle"
    ]
  },
  "tokyo-cn-ip": {
    "type": "http",
    "behavior": "ipcidr",
    "format": "text",
    "url": "https://raw.githubusercontent.com/hirosesuzu0619/shadowrocket-rules/HEAD/rules/tokyo/cn-ip.list",
    "path": "./rules/tokyo-cn-ip.list",
    "interval": 86400,
    "proxy": "🚀 节点选择"
  }
};

var RULES = [
  "GEOSITE,private,DIRECT",
  "IP-CIDR,0.0.0.0/8,DIRECT,no-resolve",
  "IP-CIDR,10.0.0.0/8,DIRECT,no-resolve",
  "IP-CIDR,100.64.0.0/10,DIRECT,no-resolve",
  "IP-CIDR,127.0.0.0/8,DIRECT,no-resolve",
  "IP-CIDR,169.254.0.0/16,DIRECT,no-resolve",
  "IP-CIDR,192.0.2.0/24,DIRECT,no-resolve",
  "IP-CIDR,192.168.0.0/16,DIRECT,no-resolve",
  "IP-CIDR,198.18.0.0/15,DIRECT,no-resolve",
  "IP-CIDR,198.51.100.0/24,DIRECT,no-resolve",
  "IP-CIDR,203.0.113.0/24,DIRECT,no-resolve",
  "IP-CIDR,224.0.0.0/3,DIRECT,no-resolve",
  "IP-CIDR6,::/127,DIRECT,no-resolve",
  "IP-CIDR6,100::/64,DIRECT,no-resolve",
  "IP-CIDR6,2001:db8::/32,DIRECT,no-resolve",
  "IP-CIDR6,3fff::/20,DIRECT,no-resolve",
  "IP-CIDR6,5f00::/16,DIRECT,no-resolve",
  "IP-CIDR6,fc00::/7,DIRECT,no-resolve",
  "IP-CIDR6,fe80::/10,DIRECT,no-resolve",
  "IP-CIDR6,ff00::/8,DIRECT,no-resolve",
  "RULE-SET,tokyo-reject,REJECT",
  "DOMAIN-SUFFIX,push.apple.com,DIRECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(DOMAIN-SUFFIX,ess.apple.com)),REJECT",
  "DOMAIN-SUFFIX,ess.apple.com,🚀 节点选择",
  "AND,((NETWORK,UDP),(DOMAIN-SUFFIX,ess.apple.com)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(DOMAIN-SUFFIX,imessage.apple.com)),REJECT",
  "DOMAIN-SUFFIX,imessage.apple.com,🚀 节点选择",
  "AND,((NETWORK,UDP),(DOMAIN-SUFFIX,imessage.apple.com)),REJECT",
  "RULE-SET,tokyo-direct,DIRECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(RULE-SET,tokyo-us)),REJECT",
  "RULE-SET,tokyo-us,🇺🇸 美国",
  "AND,((NETWORK,UDP),(RULE-SET,tokyo-us)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(RULE-SET,tokyo-proxy)),REJECT",
  "RULE-SET,tokyo-proxy,🚀 节点选择",
  "AND,((NETWORK,UDP),(RULE-SET,tokyo-proxy)),REJECT",
  "GEOSITE,category-ads-all,REJECT",
  "GEOSITE,tracker,REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(GEOSITE,openai)),REJECT",
  "GEOSITE,openai,🇺🇸 美国",
  "AND,((NETWORK,UDP),(GEOSITE,openai)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(GEOSITE,anthropic)),REJECT",
  "GEOSITE,anthropic,🇺🇸 美国",
  "AND,((NETWORK,UDP),(GEOSITE,anthropic)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(GEOSITE,google-gemini)),REJECT",
  "GEOSITE,google-gemini,🇺🇸 美国",
  "AND,((NETWORK,UDP),(GEOSITE,google-gemini)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(GEOSITE,category-ai-!cn)),REJECT",
  "GEOSITE,category-ai-!cn,🇺🇸 美国",
  "AND,((NETWORK,UDP),(GEOSITE,category-ai-!cn)),REJECT",
  "AND,((NETWORK,UDP),(DST-PORT,443),(GEOSITE,gfw)),REJECT",
  "GEOSITE,gfw,🚀 节点选择",
  "AND,((NETWORK,UDP),(GEOSITE,gfw)),REJECT",
  "RULE-SET,tokyo-cn-ip,DIRECT,no-resolve",
  "GEOSITE,cn,DIRECT",
  "AND,((NETWORK,UDP),(DST-PORT,443)),REJECT",
  "MATCH,🚀 节点选择",
  "MATCH,REJECT"
];

var DNS = {
  "enable": true,
  "ipv6": false,
  "enhanced-mode": "fake-ip",
  "respect-rules": true,
  "direct-nameserver-follow-policy": true,
  "fake-ip-range": "198.18.0.1/16",
  "fake-ip-filter": [
    "*.lan",
    "*.local",
    "+.msftconnecttest.com",
    "+.msftncsi.com",
    "time.*.com",
    "+.ntp.org",
    "+.push.apple.com"
  ],
  "nameserver": [
    "https://1.1.1.1/dns-query",
    "https://8.8.8.8/dns-query"
  ],
  "nameserver-policy": {
    "geosite:private": [
      "system"
    ],
    "+.ess.apple.com": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.imessage.apple.com": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.interactivebrokers.hk": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.ibkr.com.cn": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.geetest.com": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.turingfraud.net": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.trip.com": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.oracle.com": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "rule-set:tokyo-us": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "rule-set:tokyo-proxy": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "geosite:openai": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "geosite:anthropic": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "geosite:google-gemini": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "geosite:category-ai-!cn": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "geosite:gfw": [
      "https://1.1.1.1/dns-query",
      "https://8.8.8.8/dns-query"
    ],
    "+.push.apple.com": [
      "https://223.5.5.5/dns-query",
      "https://1.12.12.12/dns-query"
    ],
    "geosite:cn": [
      "https://223.5.5.5/dns-query",
      "https://1.12.12.12/dns-query"
    ]
  },
  "direct-nameserver": [
    "https://223.5.5.5/dns-query",
    "https://1.12.12.12/dns-query"
  ],
  "proxy-server-nameserver": [
    "https://223.5.5.5/dns-query",
    "https://1.12.12.12/dns-query"
  ],
  "default-nameserver": [
    "https://223.5.5.5/dns-query",
    "https://1.12.12.12/dns-query"
  ]
};

var STATS_NODES = {
  "stats.jp.node": "甲骨文日本",
  "stats.us.node": "甲骨文美国"
};

var JP_NAME = /(日本|东京|東京)/;
var US_NAME = /(美国|美國)/;
var INFO_NODES = /(剩余|流量|套餐|到期|重置|官网|Traffic|Expire)/i;
var TOKYO_PROXY = "🚀 节点选择";
var TOKYO_US = "🇺🇸 美国";
var FALLBACK = "🛡️ 故障转移";

function main(config) {
  var providers = {};
  for (var name in RULE_PROVIDERS) providers[name] = RULE_PROVIDERS[name];
  config["mode"] = "rule";
  config["dns"] = DNS;
  // 清理原始 proxies：剔除空元素、type: direct 节点及内置保留名节点，避免保留在配置里或触发解析异常
  var proxies = (config["proxies"] || []).filter(function (p) {
    if (!p || typeof p !== "object" || !p.name) return false;
    if (String(p.type || "").toLowerCase() === "direct") return false;
    var upper = String(p.name).toUpperCase();
    return upper !== "DIRECT" && upper !== "REJECT" && upper !== "REJECT-DROP" && upper !== "PASS";
  });
  config["proxies"] = proxies;
  // 按节点名分出日本与美国；故障转移的顺序是日本、美国、其余节点；无可用节点时一律 REJECT，绝不退回 DIRECT
  var names = proxies.map(function (p) { return p.name; }).filter(function (n) { return !INFO_NODES.test(n); });
  var jp = names.filter(function (n) { return JP_NAME.test(n); });
  var us = names.filter(function (n) { return US_NAME.test(n) && jp.indexOf(n) < 0; });
  var rest = names.filter(function (n) { return jp.indexOf(n) < 0 && us.indexOf(n) < 0; });
  var all = jp.concat(us, rest);
  var groups = JSON.parse(JSON.stringify(PROXY_GROUPS));
  var rules = RULES;
  groups.forEach(function (g) {
    if (g.name === TOKYO_PROXY) g.proxies = all.length ? [FALLBACK].concat(all) : ["REJECT"];
    if (g.name === FALLBACK) g.proxies = all.length ? all : ["REJECT"];
    // 美国组只放美国节点：美国不通时这些连接直接失败，不换日本也不直连；配置里没有美国节点时只放 REJECT
    if (g.name === TOKYO_US) g.proxies = us.length ? us : ["REJECT"];
  });
  var stats = [];
  for (var host in STATS_NODES) {
    if (names.indexOf(STATS_NODES[host]) >= 0) {
      stats.push("DOMAIN," + host + "," + STATS_NODES[host]);
      stats.push("AND,((NETWORK,UDP),(DOMAIN," + host + ")),REJECT");
    }
  }
  config["proxy-groups"] = groups;
  config["rule-providers"] = providers;
  config["rules"] = stats.concat(rules);
  return config;
}

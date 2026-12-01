# Clash Verge Rev / Mihomo

**StarDesk（2026-11-26）：** [直接订阅 StarDesk.yaml](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/StarDesk.yaml) · [使用说明](../Docs/StarDesk-Routing.md)。建议 DIRECT；当时共 27 类，之前带日期的审核统计保留历史范围。

**FaceTime（2026-12-01）：** [直接订阅 FaceTime.yaml](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/FaceTime.yaml) · [使用说明](../Docs/FaceTime-Routing.md)。4 条，建议 DIRECT，置于 Apple 之前；当前共 28 类，不能保证所有媒体流或 P2P。

2026-11-13 分流复核：保留 **26 类、5,881 条**默认条件，规则、跨端差异与验证结果见[官方依据优化报告](../Docs/Official-Optimization-2026-11-13.md)。原有订阅地址及安装入口继续使用。

[分流规则](./rule/) · [扩展脚本](./script/) · [说明文档](./Docs/)

**AI 分流复核（2026-11-13）：961 条。** [直接订阅 AI.yaml](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/AI.yaml) · [覆盖范围与使用说明](../Docs/AI-Routing.md) · [固定来源与授权](../Docs/AI-Sources.md)。原订阅地址继续使用，更新远程规则即可。

[YouTube Clean 去广告、双语字幕与底栏能力说明](./Docs/YouTubeClean.md)：安装入口及当前核心限制见说明。

[Spotify 歌词插件能力说明](./Docs/SpotifyLyrics.md)：Clash / Mihomo 无响应体脚本版本；其他客户端入口见说明。

共用图标及导入入口：[Icons](../Icons/)。

本目录包含 **28 组** `classical` 格式的远程分流规则。六个客户端的分流规则现按各自格式统一维护，详情见 [全库规则格式审核](../Docs/Rule-Format-Compliance.md)。

## 最方便的方式：扩展脚本

1. 先在 Clash Verge Rev 载入自己的节点订阅，确认代理组可用。
2. 进入「订阅 Profiles」，对要使用的订阅选择 **扩展脚本 / Extended Script**（或使用全局扩展脚本）。
3. 复制 [VergeRev.js](./script/VergeRev.js) 的完整内容粘贴保存，然后更新/启用订阅。
4. 将内核模式设为 **Rule**；到规则页检查 `Horatio-*` 规则提供者是否成功下载，日志是否出现规则命中。

注意：这个 JS 是**扩展脚本的源码**，不是代理节点订阅 URL，也不能直接当作 Mihomo YAML 导入。Clash Verge Rev 的扩展配置与扩展脚本是两个不同入口。

脚本会自动识别一个已有代理组作为默认代理策略；如果存在名字为 `TAG` 的节点或代理组，`Meta` 与 `Parsec` 优先走它，否则退回默认代理组。可直接编辑 `POLICY_OVERRIDES`。已有同名提供者的下载选项、原有绑定策略和自订规则会保留。

| 策略 | 分类 |
| --- | --- |
| DIRECT | LAN、ParsecP2P、StarDesk、FaceTime、NTP、Bilibili、Meituan、WeChat、Xiaohongshu |
| TAG（若存在） | Meta、Parsec |
| 默认代理组 | 其他规则，包括 Apple、Google、Microsoft、AI、Netflix 等 |

**优先级：** LAN 与 ParsecP2P 在前，SiriAI 先于 AI，AI 先于一般平台；服务专用集合先于 Google/Apple/Microsoft，Apple/Disney 具名 Adobe 租户先于 Adobe；现有订阅规则被保留在新规则之后，原始 MATCH 仍位于末尾。Parsec 的 UDP P2P 需要 TUN 和/或进程匹配能够正确识别；仅使用直连规则不保证复杂 NAT 下必然成功建立 P2P。

## 手动接入一组规则

下面的 `POLICY` 需改为你当前订阅中真实存在的代理组或节点名（如 `TAG`）。将 `rule-providers` 放在 Mihomo 主配置的对应字段，`RULE-SET` 放进 `rules` 且在兜底 `MATCH` 前面：

```yaml
rule-providers:
  Horatio-Meta:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Meta.yaml
    path: ./rule-providers/horatio-meta.yaml
    interval: 86400
rules:
  - RULE-SET,Horatio-Meta,POLICY
  - MATCH,POLICY
```

不要只复制 `rules` 而漏掉 `rule-providers` 声明。扩展配置中的 `rules` 在部分新版 Clash Verge Rev 中会整体覆盖原规则，批量安装建议用扩展脚本。

## 全部 Raw 地址

| 分类 | 规则下载 |
| --- | --- |
| AI | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/AI.yaml) |
| Adobe | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Adobe.yaml) |
| Apple | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Apple.yaml) |
| Bilibili | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Bilibili.yaml) |
| Disney | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Disney.yaml) |
| GitHub | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/GitHub.yaml) |
| Google | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Google.yaml) |
| HBOMAX | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/HBOMAX.yaml) |
| Infuse | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Infuse.yaml) |
| LAN | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/LAN.yaml) |
| Meituan | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Meituan.yaml) |
| Meta | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Meta.yaml) |
| Microsoft | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Microsoft.yaml) |
| NTP | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/NTP.yaml) |
| Netflix | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Netflix.yaml) |
| Parsec | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Parsec.yaml) |
| ParsecP2P | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/ParsecP2P.yaml) |
| SiriAI | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/SiriAI.yaml) |
| StarDesk | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/StarDesk.yaml) |
| FaceTime | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/FaceTime.yaml) |
| Spotify | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Spotify.yaml) |
| Telegram | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Telegram.yaml) |
| TikTok | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/TikTok.yaml) |
| Twitter | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Twitter.yaml) |
| WeChat | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/WeChat.yaml) |
| Weverse | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Weverse.yaml) |
| Wikimedia | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Wikimedia.yaml) |
| Xiaohongshu | [Raw](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/Xiaohongshu.yaml) |

## 转换说明

- 根据仓库原版 Loon 分流集转换，使用 DOMAIN、DOMAIN-SUFFIX、IP-CIDR、IP-CIDR6、IP-ASN 及原生 `no-resolve`；无边界关键词、共享设施误归类与同组完整覆盖的冗余已经清理。
- Mihomo 不支持旧版 `USER-AGENT` 规则，因此共跳过 47 条；每份受影响文件顶部也有说明。不是百分之百语义等效，但其余支持的原规则得以保留。
- 保留 Parsec 控制连接代理及 ParsecP2P 的 STUN/进程 UDP；原来源埠 9000 方式移到[可选文件](./rule/optional/ParsecP2P-Port9000.yaml)，需要额外引用，不自动启用。所有文件须使用 `behavior: classical`，不能用 `behavior: domain`。
- 实际路由效果还取决于 DNS、TUN、进程匹配和节点 UDP 支持；建议用 Clash Verge Rev 的连接与日志页面确认。

分流与扩展脚本复核：2026-11-13。当前范围见[本轮优化与验证](../Docs/Official-Optimization-2026-11-13.md)，维护者复跑方法见[开发说明](../Docs/Development.md)。

## 相关说明

- [Parsec 跨客户端分流](./Docs/Parsec.md)
- [返回仓库首页](../README.md)

## 美团外卖去广告

- [兼容性说明与客户端版本](./Docs/MeituanWaimai.md)

美团外卖的开屏广告需要 HTTPS 响应改写；当前标准核心的能力限制及其他客户端版本见说明。

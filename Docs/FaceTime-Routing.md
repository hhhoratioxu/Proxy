# FaceTime 跨客户端分流 1.0.0

更新：2026-12-01。独立分类，建议 DIRECT，规则文件不写死策略。六端覆盖不同，不宣称完整识别 FaceTime 或保证 P2P。已有 Apple 分类和订阅地址不变；FaceTime 必须优先于 Apple。

## 订阅地址

| 客户端 | Raw URL | 建议策略 | 范围 |
| --- | --- | --- | --- |
| Surge | [FaceTime.list](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Surge/rule/FaceTime.list) | DIRECT | 4：域名 + Apple IPv4/UDP 端口组合 |
| Loon | [FaceTime.lsr](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Loon/rule/FaceTime.lsr) | DIRECT | 4：域名 + Apple IPv4/UDP 端口组合 |
| Clash | [FaceTime.yaml](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/FaceTime.yaml) | DIRECT | 4：域名 + Apple IPv4/UDP 端口组合 |
| Egern | [FaceTime.yaml](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Egern/rule/FaceTime.yaml) | DIRECT | 2：域名 + 单个实测 Apple 服务 IP |
| Shadowrocket | [FaceTime.list](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Shadowrocket/rule/FaceTime.list) | DIRECT | 2：域名 + 单个实测 Apple 服务 IP |
| QuantumultX | [FaceTime.list](https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/QuantumultX/rule/FaceTime.list) | DIRECT | 2：域名 + 单个实测 Apple 服务 IP |

## 设计依据

- [Apple 防火墙端口说明](https://support.apple.com/102036)：FaceTime 使用 UDP 3478–3497、16384–16387、16393–16402；NAT 环境可能使用其他端口。TCP 80/443/5223 为通用服务，未添加端口直连。
- [Apple 平台安全 FaceTime](https://support.apple.com/guide/security/seca331c55cd/web)：通过 APNs 和 STUN/ICE 协商，在可能时建立 P2P；内容端到端加密。
- [Apple Developer FaceTime 链接](https://developer.apple.com/documentation/livecommunicationkit/providing-captioning-for-a-facetime-call) 明确使用 facetime.apple.com；该域名覆盖 Web/邀请链接，不等于原生媒体端点列表。
- 2026-12-01 一次 iOS Surge FaceTime 实测日志：初始目的 Apple IPv4 17.188.178.26:3485/UDP、本地源端口 16394，Port Map 模式将多个远端合并为同一个会话，原命中 Apple 策略。此处只记录 Apple 服务地址，不记录通话参与者地址。Apple IP 归属参考 [Apple 企业网络](https://support.apple.com/101555)。
- Surge/Loon/Mihomo 以 UDP AND Apple 17.0.0.0/8 AND 上述目的端口作为启发式规则。不会将全部 Apple IP 或全部 STUN/UDP 改成 DIRECT。其他 Apple 服务使用相同端口时仍可能命中。
- Egern、Shadowrocket、Quantumult X 使用保守兼容入口：已观察的单个 Apple /32 和专用域名。此 /32 可能轮换、也可能服务其他 Apple 业务；不能覆盖其他媒体 IP。未猜测远程逻辑集合结构或 undocumented 规则语法。Egern 本地逻辑补充见下。
- APNs、IDS、ess.apple.com 和 push.apple.com 被其他 Apple 功能共享，不单独改变其策略。各客户端对后续 UDP 目的变化的处理可能不同。不能把 Surge Port Map 行为推广到所有客户端。

## 导入

Surge / Shadowrocket：在现有 [Rule] 中添加对应 URL，置于 Apple 规则之前：

```ini
RULE-SET,https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Surge/rule/FaceTime.list,DIRECT,update-interval=86400
RULE-SET,https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Shadowrocket/rule/FaceTime.list,DIRECT
```

两行分别属于两个客户端，不要同时导入。Surge [规则集](https://manual.nssurge.com/rules/ruleset.html)、[端口](https://manual.nssurge.com/rules/source-and-port.html)、[协议](https://manual.nssurge.com/rules/protocol-and-network.html)。

Loon：3.1.7+，使用 [逻辑](https://nsloon.app/docs/Rule/logic_rule/)、[端口](https://nsloon.app/docs/Rule/port_rule/)、[协议](https://nsloon.app/docs/Rule/protocol_rule/) 和[订阅规则](https://nsloon.app/docs/Rule/sub_rule/)；[规则优先级](https://nsloon.app/docs/Rule/)为本地 > 插件 > 订阅。若 Apple 本地或插件规则提前命中，请调整冲突规则或将 FaceTime 条件复制至本地 [Rule] 并追加 DIRECT。

```ini
[Remote Rule]
https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Loon/rule/FaceTime.lsr, policy=DIRECT, tag=FaceTime, enabled=true
```

Quantumult X：依照[官方示例](https://github.com/crossutility/Quantumult-X/blob/master/sample.conf)，导入现有 [filter_remote]，选择 direct，检查是否被其他更高优先级规则覆盖。

```ini
https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/QuantumultX/rule/FaceTime.list, tag=FaceTime, force-policy=direct, update-interval=86400, enabled=true
```

Egern：在现有 rules 序列中添加，排在 Apple 之前。可选的本地 AND 逻辑使用[官方规则文档](https://egernapp.com/docs/configuration/rules/)中的字段；如果使用下面 AND 补充，则可以不启用 /32 兼容入口中的 IP 条件（保留专用域名）。

```yaml
- rule_set:
    match: https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Egern/rule/FaceTime.yaml
    policy: DIRECT
    update_interval: 86400
- and:
    match:
      - protocol:
          match: udp
      - dest_port:
          match: "3478-3497,16384-16387,16393-16402"
      - ip_cidr:
          match: 17.0.0.0/8
          no_resolve: true
    policy: DIRECT
```

Clash / Mihomo：在 rule-providers 中声明 classical YAML，RULE-SET 放在 Apple 之前。使用仓库 VergeRev.js 的用户重新复制更新后脚本即可，FaceTime 默认 DIRECT，保留既有自定义策略。见 [Mihomo 规则](https://wiki.metacubex.one/en/config/rules/)。

```yaml
rule-providers:
  FaceTime:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/hhhoratioxu/Proxy/main/Clash/rule/FaceTime.yaml
    path: ./rules/FaceTime.yaml
    interval: 86400
rules:
  - RULE-SET,FaceTime,DIRECT
  # 此处继续保留原有规则
```

## 可选：独立 IP-only UDP 媒体流

如果实际抓包显示新的 UDP 会话没有经过 Apple 初始端口，且源端口落在媒体端口范围，可选择以下本地规则。它们不是 FaceTime 独占标识，可能让其他应用的 UDP 流量绕过代理；因此不默认启用。Surge SRC-PORT 需 iOS 5.8.4+/Mac 5.4.4+，Loon 3.1.7+。先检查实际请求记录再决定，不使用对方 IP 写死规则。

```ini
AND,((PROTOCOL,UDP),(SRC-PORT,16384-16387)),DIRECT
AND,((PROTOCOL,UDP),(SRC-PORT,16393-16402)),DIRECT
```

Mihomo 对应写法（本地 rules）：

```yaml
- 'AND,((NETWORK,udp),(SRC-PORT,16384-16387)),DIRECT'
- 'AND,((NETWORK,udp),(SRC-PORT,16393-16402)),DIRECT'
```

## 验收与边界

重新下载规则，挂断后重拨。检查新会话的命中规则、Policy、UDP 上传下载、是否出现多个远端地址；DIRECT 表示不经过代理节点，不意味着一定实现 P2P。需用实际两端日志/受控抓包确认最终媒体路径。IPv4 足够尝试 P2P，不强制启用 IPv6，不修改 DNS、UPnP、MITM 或其他 General 设置。跨国通话、CGNAT、防火墙与 UDP 限制可能使中继或优质代理路径更稳；代理需支持 UDP 转发。DIRECT 一般减少额外转发和机场用量。客户端实机导入、真实通话和 NAT 穿透尚未验收。

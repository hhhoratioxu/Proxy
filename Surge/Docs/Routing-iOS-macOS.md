# Surge iOS 与 macOS 分流配置

官方文档核对日期：**2026-12-04**。

本目录继续使用 Surge 原生 `RULE-SET`，共享服务列表保持原订阅地址。新增的 [共用规则顺序示例](../Profiles/Rules-iOS-macOS.dconf) 展示怎样把这些列表放入已有配置；[Mac 进程补充列表](../rule/macos/) 是可选项。规则列表只描述匹配条件，出口由主配置引用时选择。

## 如何应用

1. 在 Surge 中备份当前配置，打开现有 `[Rule]` 区段，对照[顺序示例](../Profiles/Rules-iOS-macOS.dconf)调整你正在使用的列表。已有同 URL 的条目应移动或修改，避免再添加一次。
2. 保留自己的更具体例外与阻断规则。示例中的 `AI`、`Apple`、`WeChat` 等都是需要已存在的策略名称；将它们替换成你实际的节点或策略组，或者按需要改为 `DIRECT`。示例不会创建策略组。
3. 需要时启用文末注释中的 Mac 进程补充，保持它们位于所有服务规则之后、最终 IP/GEOIP 与 `FINAL` 之前。
4. 保存并在外部资源/规则集管理中手动更新相关规则。重新打开连接，再到请求记录查看命中的规则集、子规则和出口策略。

`.dconf` 文件只包含 `[Rule]` **片段**，没有节点、订阅凭据、`[General]` 或 `FINAL`，不能直接作为完整配置导入，也不需要用它整份覆盖当前配置。已有的 DNS、IPv6、模块、最终 GEOIP 与 `FINAL` 继续由原配置管理。完整配置仍需要有效的最终规则。[官方规则说明](https://manual.nssurge.com/rules/overview.html)

## 顺序为什么这样安排

Surge 通常按从上到下的顺序决定出口，首条命中即结束。`pre-matching` 拒绝规则优先检查；全局直连或全局代理模式也不会按这份顺序执行。因此以下是服务列表之间的相对关系，不是让所有规则无条件置顶。[匹配顺序](https://manual.nssurge.com/rules/overview.html)

| 相对顺序 | 目的 |
| --- | --- |
| LAN、ParsecP2P、StarDesk、AppleTransfer、NTP 靠前 | 为局域网、远程桌面协商、Apple 传输和时间服务保留所选直连例外 |
| ParsecP2P 在 Parsec 前 | 区分直连协商/UDP 与 Parsec 控制连接的策略 |
| SiriAI 在 AI 前；AI 在一般平台前 | 防止专用服务先被更大分类接管 |
| GitHub 在 Microsoft 前 | 保留 GitHub 独立选择出口的能力 |
| AppleTransfer / FaceTime 在 Apple 前 | 下载、传输及通话例外先于 Apple 通用集合 |
| Apple、Disney 在 Adobe 前 | 保留这些列表中具名 Adobe 租户的已有分流意图 |
| 可选 Mac 进程规则在服务规则之后 | 只补充未被前面服务规则命中的本机连接 |

仓库部分服务存在有意保留的交集。示例参考既有[分流顺序](../../Clash/script/VergeRev.js)的语义，实际使用 Surge 语法；没有将其他客户端的规则字段直接搬过来。你自己的下载例外、游戏规则或特定域名仍应放在相应宽泛规则之前。

### AppleTransfer 与 FaceTime

[`AppleTransfer.list`](../rule/AppleTransfer.list) 有 9 条条件：iCloud 内容域名、4 个既有精确 App 下载主机，以及 [`FaceTime.list`](../rule/FaceTime.list) 的全部 4 条条件。示例使用 `AppleTransfer → DIRECT`，独立 FaceTime 引用默认注释，因此 **29 个共享主列表对应 28 条默认启用引用**。

| 你的需求 | 用法 |
| --- | --- |
| iCloud Drive / Photos、App Store 下载与 FaceTime 都直连 | 使用 AppleTransfer，置于 Apple 前 |
| 只给 FaceTime 指定策略 | 使用独立 FaceTime 列表；不需要 AppleTransfer 时可移除其引用 |
| FaceTime 与其他 Apple 传输使用不同策略 | 把独立 FaceTime 引用放在 AppleTransfer 前，并分别选择策略 |

列表匹配的是主机名或协议/端口/IP 组合，不是 App 独占标识。共享下载端点可能承载其他内容；FaceTime 的组合条件也不能识别所有通话媒体流。`DIRECT` 表示直接连接，不保证建立 P2P，也不会绕过 NAT 或网络防火墙。范围与依据见 [FaceTime 分流说明](../../Docs/FaceTime-Routing.md)。

Apple 的[企业网络要求](https://support.apple.com/101555)将 `*.icloud-content.com` 列为 iCloud 服务，未保证它只承载 Drive 和照片。四个精确下载主机是保留的兼容条件，并非本次由官方完整端点清单重新认证；没有据此扩大为全部 `icloud.com`、`itunes.apple.com`、共享 CDN 或单独的 `17.0.0.0/8`。

## Mac 进程补充：按需启用

[`rule/macos/`](../rule/macos/) 下的 AI、Telegram、Spotify、WeChat、Steam 列表各提供应用包路径前缀与可执行文件名两种匹配。AI 文件当前针对 ChatGPT App，文件名不表示识别所有 AI 应用。Steam 示例指向现有 `Game` 策略，其余指向同名策略。

**这些列表要求 Surge Mac 6.0 或更新版本**，因为应用包前缀匹配依赖该版本。示例默认全部关闭；启用时只删除引用行最前面的 `# `，保留行尾的 `#!MACOS-ONLY`。进程名、路径区分大小写，自定义安装位置或不同版本的可执行文件名应以请求记录为准。[进程规则](https://manual.nssurge.com/rules/process.html)

进程补充只识别 Mac 本机的来源进程，不能识别由 Mac 网关转发的 iPhone、Windows 等远端设备上的 App；远端设备继续依赖域名、IP 等可见条件。它也不保证覆盖应用交给共享系统服务的后台下载，或应用包外的所有辅助进程。本方案不使用要求更高版本的 `include-children`，也不把 WebKit、`nsurlsessiond` 等共享进程整体归入某个应用。

Mac 若要接管应用原生 UDP 或不遵循系统代理的连接，需要启用 **Enhanced Mode**。只打开系统 HTTP 代理，不能据此判断这些请求已进入规则引擎。iOS 的 VIF 接管则属于已启动的 Surge VPN。[Enhanced Mode](https://manual.nssurge.com/features/enhanced-mode.html)

### 共用配置的平台条件

`#!IOS-ONLY`、`#!MACOS-ONLY` 简写需 **Surge iOS 5.14.3+ / Mac 5.10.0+**；上述可选列表整体仍按更高的 Mac 6.0 要求使用。条件写在主配置的 `RULE-SET` 引用行，远程 `.list` 内不依赖未明确说明支持的条件标记。iOS 本身不提供进程匹配能力。[平台差异](https://manual.nssurge.com/getting-started/platform-differences.html)

旧客户端可能把行尾条件当普通注释。官方还说明，使用 UI 修改配置时条件可能丢失；编辑共用配置后应检查这些标记是否仍在。条件最适合通过文本或托管配置维护。[行条件](https://manual.nssurge.com/profile/requirement.html)

## 保留 RULE-SET 与原有匹配边界

共享列表混合域名、IP、ASN、HTTP 头和逻辑规则。`RULE-SET` 支持这种格式，而且当前 Surge 已对域名及较大的 IP 集合建立索引。`DOMAIN-SET` 适合纯域名列表，采用另一种文件格式；把调用类型直接改名会失去兼容性。本次保留现有格式，不把格式迁移当作未经测量的速度提升。[规则集](https://manual.nssurge.com/rules/ruleset.html)

`DOMAIN` 只匹配一个主机名；`DOMAIN-SUFFIX` 同时匹配该域及其子域。精确 CDN/API 例外与宽泛平台规则用途不同，不能为了减少条数而随意扩大匹配范围。[域名规则](https://manual.nssurge.com/rules/domain.html)

### no-resolve

现有主列表的 IP 条件已使用 `no-resolve`，包括逻辑规则内的 IP 条件。它的含义是：**未取得地址的域名请求不会为了这条 IP 规则触发 DNS 查询**；已知 IP 的请求仍能匹配。它不禁止后续规则、直连建连或应用本身需要的 DNS，也不代表域名一定能命中本地网段。[IP 规则](https://manual.nssurge.com/rules/ip.html)

例如，一个自定义内网域名若没有域名规则覆盖，且此时地址尚未解析，前置 LAN IP 条件会跳过它；需要在已有配置中给该域名明确的本地规则。不要将所有最终 GEOIP/CN 兜底机械地加上 `no-resolve`，否则原本依赖 DNS 结果的分流可能被跳过。

### HTTP 头与逻辑规则

`USER-AGENT` 需要 Surge HTTP 引擎能读取相应头部。未解密 HTTPS 只有客户端在代理 CONNECT 请求中提供该头时才可能匹配，不能用它保证识别任意 HTTPS App，也不能靠它匹配原生 UDP。本方案不要求为了分流扩大 MITM 范围。[HTTP 规则](https://manual.nssurge.com/rules/http.html)

FaceTime 使用协议、端口与 Apple IP 范围的组合；ParsecP2P 另有 Mac 进程 UDP 条件。逻辑条件仍需流量进入 Surge，并满足客户端支持的规则类型；不能据此声称已验证所有 iOS/Mac 真机行为。[逻辑规则](https://manual.nssurge.com/rules/logical.html)

## 更新与检查

示例的 `update-interval=86400` 表示按 24 小时间隔检查远程列表；负数会关闭自动更新。**更新列表不会替你重排主配置、创建策略组或自动启用可选进程列表。**本次新增的顺序与可选引用需要按上文应用一次，后续列表内容继续由原 URL 获取。[远程规则更新](https://manual.nssurge.com/rules/ruleset.html)

应用后查看新连接的实际命中情况，尤其是 AppleTransfer、SiriAI、GitHub 与可选 Mac 进程规则。已有连接可能继续沿用建立时的出口，应用规则后可重新打开相关 App 连接；通话测试应挂断后重拨。

自动化检查与真机验收分开：文件语法、引用顺序和代表性匹配检查通过，不等于已经完成 iPhone/Mac 联网、下载测速、UDP 或 P2P 验收。官方[在线配置校验](https://manual.nssurge.com/tools/profile-validation.html)只检查完整配置文本，不下载远程规则；片段需要结合完整配置及已有策略才能检查。Mac 也可使用[官方 CLI](https://manual.nssurge.com/tools/cli.html)检查配置。

### 本轮验证记录（2026-12-04）

- 29 份公共列表共 5,934 条条件；5 份 Mac 可选列表共 10 条条件；原有来源端口可选列表另有 1 条。
- 六端共同分类仍严格比较；Surge 专有 AppleTransfer 与 Mac 列表单独完整纳入检查，未知测试分类会失败。
- 2,019 项离线匹配断言、42 项 Python 测试通过，包含 AppleTransfer 正反例、FaceTime 子集一致性、Mac 进程路径边界与实际示例顺序。
- 既有 154 组域名交集在新示例中的首条命中检查通过；公共列表未添加、删除或扩大任何匹配条件。
- 官方在线服务版本接口返回 `6012000`。将公开规则展开为完整检查配置后，提交解析请求返回 HTTP 403，未得到原生解析结果；本轮不记为原生验证通过。没有访问或修改你的设备配置。

维护时可在仓库根目录运行 `python3 tools/validate_rules.py` 及 `python3 -m unittest discover -s tests -p 'test_*.py' -v`。这些检查不发送用户流量，也不模拟真实 DNS、VPN 或 P2P 网络环境。

[返回 Surge](../README.md) · [顺序示例](../Profiles/Rules-iOS-macOS.dconf) · [共享规则列表](../rule/)

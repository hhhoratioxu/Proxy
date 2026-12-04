# Surge iOS 与 macOS 分流配置

官方文档核对日期：**2026-12-04**。

**全部规则供 iOS 与 Mac 共用同一套订阅和引用。**本目录使用 Surge 原生 `RULE-SET`；AI、Telegram、Spotify、WeChat 的 Mac 进程条件已并入原同名列表，新增两端共用的 [`Steam.list`](../rule/Steam.list)。iOS 忽略进程条件，Mac 在同一列表中使用它们。规则列表只描述匹配条件，出口由主配置引用时选择。[官方进程规则](https://manual.nssurge.com/rules/process.html)

[共用规则顺序示例](../Profiles/Rules-iOS-macOS.dconf)包含全部服务的引用，使用同一份 `[Rule]` 片段即可。30 个公共主列表共 5,950 条条件；示例默认启用 29 个引用，因为 AppleTransfer 已包含独立 FaceTime 列表的全部条件。

## 如何应用

1. 在 Surge 中备份当前配置，打开现有 `[Rule]` 区段，对照[顺序示例](../Profiles/Rules-iOS-macOS.dconf)调整你正在使用的列表。已有同 URL 的条目应移动或修改，避免再添加一次。
2. 保留自己的更具体例外与阻断规则。示例中的 `AI`、`Apple`、`WeChat` 等都是需要已存在的策略名称；将它们替换成你实际的节点或策略组，或者按需要改为 `DIRECT`。示例不会创建策略组。
3. 若已添加上一轮的独立 Mac 引用，请移除它们。AI、Telegram、Spotify、WeChat 继续使用原有公共 URL；Steam 换成共用的 `Surge/rule/Steam.list`，示例绑定已有 `Game` 策略。旧 Mac 目录已退役，不再使用单独引用。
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
| 特定下载、域名或游戏例外在对应应用 RULE-SET 前 | Mac 进程条件会随该应用列表参与匹配，后面的域名例外不能覆盖已命中的进程 |

仓库部分服务存在有意保留的交集。示例参考既有[分流顺序](../../Clash/script/VergeRev.js)的语义，实际使用 Surge 语法，并加入共用 Steam 列表。**合并后，进程条件就在对应应用 RULE-SET 的当前位置生效，不再统一等到全部服务域名规则之后执行。**例如，Mac 上由 Steam 客户端发起的请求可能在 Steam 列表处确定 `Game` 策略；若需要对特定下载域名另设出口，应把该例外放在 Steam 列表之前。

### AppleTransfer 与 FaceTime

[`AppleTransfer.list`](../rule/AppleTransfer.list) 有 9 条条件：iCloud 内容域名、4 个既有精确 App 下载主机，以及 [`FaceTime.list`](../rule/FaceTime.list) 的全部 4 条条件。示例使用 `AppleTransfer → DIRECT`，独立 FaceTime 引用默认注释，因此 **30 个共享主列表对应 29 条默认启用引用**。这里的独立 FaceTime 只用于单独选择该服务的策略，两端仍共用相同地址。

| 你的需求 | 用法 |
| --- | --- |
| iCloud Drive / Photos、App Store 下载与 FaceTime 都直连 | 使用 AppleTransfer，置于 Apple 前 |
| 只给 FaceTime 指定策略 | 使用独立 FaceTime 列表；不需要 AppleTransfer 时可移除其引用 |
| FaceTime 与其他 Apple 传输使用不同策略 | 把独立 FaceTime 引用放在 AppleTransfer 前，并分别选择策略 |

列表匹配的是主机名或协议/端口/IP 组合，不是 App 独占标识。共享下载端点可能承载其他内容；FaceTime 的组合条件也不能识别所有通话媒体流。`DIRECT` 表示直接连接，不保证建立 P2P，也不会绕过 NAT 或网络防火墙。范围与依据见 [FaceTime 分流说明](../../Docs/FaceTime-Routing.md)。

Apple 的[企业网络要求](https://support.apple.com/101555)将 `*.icloud-content.com` 列为 iCloud 服务，未保证它只承载 Drive 和照片。四个精确下载主机是保留的兼容条件，并非本次由官方完整端点清单重新认证；没有据此扩大为全部 `icloud.com`、`itunes.apple.com`、共享 CDN 或单独的 `17.0.0.0/8`。

## 同一份列表在两端如何工作

AI、Telegram、Spotify、WeChat、Steam 的公共列表同时保留服务域名与两条 Mac 进程条件：应用包路径前缀和可执行文件名。无需额外订阅，也无需平台条件标记。iOS 忽略进程规则，继续按列表里支持的域名、IP 等条件分流。[平台差异](https://manual.nssurge.com/getting-started/platform-differences.html)

| 共用列表 | 当前条目数 | 本轮合入的进程匹配 | 示例策略 |
| --- | ---: | --- | --- |
| AI | 953 | ChatGPT Mac App | AI |
| Telegram | 54 | Telegram Mac App | Telegram |
| Spotify | 32 | Spotify Mac App | Spotify |
| WeChat | 34 | WeChat Mac App | WeChat |
| Steam | 8 | Steam Mac 客户端 | Game |

AI 的两条进程条件针对 ChatGPT App，不表示按进程识别所有 AI 应用。微信需要始终直连时，把共用引用的 `WeChat` 策略改成 `DIRECT` 即可，两端使用同一选择。

**应用包前缀匹配需要 Surge Mac 6.0 或更新版本。**进程名、路径区分大小写，自定义安装位置、Telegram 变体或名为 Weixin 的版本应以请求记录为准。Mac 进程规则只识别本机来源进程，不能识别由 Mac 网关转发的 iPhone、Windows 等远端设备上的 App；远端设备继续依赖域名、IP 等可见条件。它也不保证覆盖共享系统服务的后台下载、应用包外的辅助进程或 Steam 启动的独立游戏。本方案不使用要求更高版本的 `include-children`，也不把共享 WebKit、`nsurlsessiond` 进程整体归入某个应用。[进程规则](https://manual.nssurge.com/rules/process.html)

Mac 若要接管应用原生 UDP 或不遵循系统代理的连接，需要启用 **Enhanced Mode**。只打开系统 HTTP 代理，不能据此判断这些请求已进入规则引擎。iOS 的 VIF 接管则属于已启动的 Surge VPN。[Enhanced Mode](https://manual.nssurge.com/features/enhanced-mode.html)

### Steam 共用列表的范围

[`Steam.list`](../rule/Steam.list) 包含 Valve 官方网络要求列出的 `steampowered.com`、`steamcommunity.com`、`steamgames.com`、`steamusercontent.com`、`steamcontent.com`、`steamstatic.com` 六个域名后缀，以及两条 Mac 客户端进程条件。两端统一引用此文件，示例出口为已有 `Game` 策略。[Valve 官方说明](https://help.steampowered.com/en/faqs/view/2EA8-4D75-DA21-31EB)

此列表没有加入共享 `akamaihd.net`、整个 Valve ASN 或通用端口；匹配不到的共享 CDN 或游戏连接继续由后面的规则处理。因此它不保证识别每款 Steam 游戏、所有下载地址或所有联机 UDP。

## 保留 RULE-SET 与原有匹配边界

共享列表混合域名、IP、ASN、进程、HTTP 头和逻辑规则。`RULE-SET` 支持这种格式，而且当前 Surge 已对域名及较大的 IP 集合建立索引。`DOMAIN-SET` 适合纯域名列表，采用另一种文件格式；把调用类型直接改名会失去兼容性。本次保留现有格式，不把格式迁移当作未经测量的速度提升。[规则集](https://manual.nssurge.com/rules/ruleset.html)

`DOMAIN` 只匹配一个主机名；`DOMAIN-SUFFIX` 同时匹配该域及其子域。精确 CDN/API 例外与宽泛平台规则用途不同，不能为了减少条数而随意扩大匹配范围。[域名规则](https://manual.nssurge.com/rules/domain.html)

### no-resolve

现有主列表的 IP 条件已使用 `no-resolve`，包括逻辑规则内的 IP 条件。它的含义是：**未取得地址的域名请求不会为了这条 IP 规则触发 DNS 查询**；已知 IP 的请求仍能匹配。它不禁止后续规则、直连建连或应用本身需要的 DNS，也不代表域名一定能命中本地网段。[IP 规则](https://manual.nssurge.com/rules/ip.html)

例如，一个自定义内网域名若没有域名规则覆盖，且此时地址尚未解析，前置 LAN IP 条件会跳过它；需要在已有配置中给该域名明确的本地规则。不要将所有最终 GEOIP/CN 兜底机械地加上 `no-resolve`，否则原本依赖 DNS 结果的分流可能被跳过。

### HTTP 头与逻辑规则

`USER-AGENT` 需要 Surge HTTP 引擎能读取相应头部。未解密 HTTPS 只有客户端在代理 CONNECT 请求中提供该头时才可能匹配，不能用它保证识别任意 HTTPS App，也不能靠它匹配原生 UDP。本方案不要求为了分流扩大 MITM 范围。[HTTP 规则](https://manual.nssurge.com/rules/http.html)

FaceTime 使用协议、端口与 Apple IP 范围的组合；ParsecP2P 另有 Mac 进程 UDP 条件。逻辑条件仍需流量进入 Surge，并满足客户端支持的规则类型；不能据此声称已验证所有 iOS/Mac 真机行为。[逻辑规则](https://manual.nssurge.com/rules/logical.html)

## 更新与检查

示例的 `update-interval=86400` 表示按 24 小时间隔检查远程列表；负数会关闭自动更新。更新 AI、Telegram、Spotify、WeChat 原订阅后，Mac 会使用已合并的进程条件。**更新列表不会替你重排主配置、创建策略组、删除旧 Mac 引用或添加 Steam 新引用。**按上文完成一次迁移后，两端持续使用同一套公共 URL。[远程规则更新](https://manual.nssurge.com/rules/ruleset.html)

应用后查看新连接的实际命中情况，尤其是 AppleTransfer、SiriAI、GitHub、Steam 与并入服务列表的 Mac 进程条件。已有连接可能继续沿用建立时的出口，应用规则后可重新打开相关 App 连接；通话测试应挂断后重拨。

自动化检查与真机验收分开：文件语法、引用顺序和代表性匹配检查通过，不等于已经完成 iPhone/Mac 联网、下载测速、UDP 或 P2P 验收。官方[在线配置校验](https://manual.nssurge.com/tools/profile-validation.html)只检查完整配置文本，不下载远程规则；片段需要结合完整配置及已有策略才能检查。Mac 也可使用[官方 CLI](https://manual.nssurge.com/tools/cli.html)检查配置。

### 验证范围（2026-12-04）

- 30 份公共主列表共 5,950 条条件；原有来源端口可选列表另有 1 条。Mac 进程条件已计入对应公共列表，不再单独统计。
- **46 项 Python 单元测试、2,066 项离线匹配断言通过**；跨客户端校验覆盖 170 份主列表、35,518 条条件。
- 检查范围包括已有服务覆盖、AppleTransfer 正反例、FaceTime 子集一致性、Mac 进程路径边界、Steam 域名边界及共用示例的首条命中顺序。
- 29 条活动共用引用、Steam 到 `Game` 的策略映射、无平台条件标记，以及既有 154 组域名交集的首条命中检查通过。
- 进程条件的合并会影响 Mac 上此前未识别的请求，也可能先于后续服务域名规则决定出口；检查时需分别核对 iOS 忽略进程条件与 Mac 在对应列表位置匹配的行为。
- 官方在线服务版本接口曾返回 `6012000`；提交公开检查配置时返回 HTTP 403，未得到原生解析结果。当前不宣称原生解析或你的设备流量验收通过。

维护时可在仓库根目录运行 `python3 tools/validate_rules.py` 及 `python3 -m unittest discover -s tests -p 'test_*.py' -v`。这些检查不发送用户流量，也不模拟真实 DNS、VPN 或 P2P 网络环境。

[返回 Surge](../README.md) · [顺序示例](../Profiles/Rules-iOS-macOS.dconf) · [共享规则列表](../rule/)

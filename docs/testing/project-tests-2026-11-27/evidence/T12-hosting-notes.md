# 四份报告的局域网长期托管

恢复日期：2026-11-19（北京时间）。服务没有到期时间，按持续运行至少到 2026-12-19 的目标配置。

## 访问地址

2026-11-20：用户确认连接公司 Wi-Fi 的手机可以打开 IP 链接，但打不开主机名链接。该手机请使用下表的 IP 地址。只有设备和网络均支持 Bonjour/mDNS 时，主机名才能使用并跟随电脑的 DHCP 地址变化；同一 Wi-Fi 名称不代表所有设备都能解析 `.local`。

| 页面 | 主机名地址（已知手机无法使用） | 当前 IP 地址（手机已验证连通，会随 DHCP 变化） |
| --- | --- | --- |
| App「我的」页截图参考 | http://LAN_HOST:8880/report.html | http://LAN_HOST:8880/report.html |
| 虎牙「我的」页改版参考 | http://LAN_HOST:8879/report.html | http://LAN_HOST:8879/report.html |
| 国内外 App 搜索页图册 | http://LAN_HOST:8890/ | http://LAN_HOST:8890/ |
| 国内外 App 会员页图册 | http://LAN_HOST:8790/ | http://LAN_HOST:8790/ |

原来的 `172.25.184.73` 已不是这台电脑的 IP，因此文档中的旧链接需要替换。没有给电脑强行添加旧 IP，以免与局域网中的其他设备冲突。

## 故障与修复

- 原来的四个 `http.server` 进程仍在，但电脑的 IP 已变成 `172.25.179.184`。
- 会员页还只监听旧 IP，已经改为和其他页面一样监听 `0.0.0.0`。
- 临时后台进程已替换为 macOS launchd 管理，登录后启动，进程退出后自动重启。
- 四份站点完整复制至固定托管目录，共 109 个文件；原文件保留。托管不依赖 Codex、终端或工作目录保持打开，也不依赖 Codex 缓存中的 Python。
- 常驻发布 Bonjour 服务，使 `lycdeimac.local` 保持注册；电脑 IP 变化由 Bonjour 重新公告。
- `caffeinate -i -s` 防止自动休眠；熄屏与锁屏仍可正常工作。
- 每 300 秒检查四个站点。连续两次 HEAD 请求失败则重启对应服务，单次超时 4 秒。
- HTTP 日志超过 5 MiB 时，在下次检查时轮转并重启对应进程，每个端口只保留一份旧日志。健康检查日志另有轮转。

## 持续访问的条件

这台 iMac 需要持续供电、联网；重启后需要登录 lyc 账户，登录时 launchd 自动启动服务。锁屏可以继续访问；关机、断网和未登录期间无法访问。

其他设备需要能连接此电脑的端口。主机名已在服务器本机解析和访问验证，2026-11-19 用户也曾确认当时的当前设备可以打开；这不能证明所有手机均可解析。2026-11-20 用户进一步确认手机的 IP 链接可用、主机名不可用，手机侧的 Bonjour/mDNS 可用性尚未建立，具体是设备、浏览器还是网络限制尚未确定。

要使所有已能通过 IP 访问的设备在一个月内持续使用同一链接，需要网络管理员为该电脑配置 DHCP 地址保留；若还需要固定域名，应使用设备可访问的公司内网 DNS。当前 DHCP 租期为 691200 秒（8 天）；租约可能续用同一地址，但不能把当前数字 IP 当成一个月固定不变的保证。网管所需信息见本目录 `network-admin-request.md`。

不要在没有地址分配权限的情况下手动占用旧 IP。原数字 IP 链接只有在网络管理员明确分配该地址后才能安全恢复为原样。

## 固定文件位置

- 运行目录：`${LOCAL_HOME}/Library/Application Support/LocalReportHosting/`
- 网页快照：运行目录中的 `sites/8880`、`sites/8879`、`sites/8890`、`sites/8790`
- 内容校验与来源清单：运行目录中的 `manifest.json`
- 最近一次健康检查：运行目录中的 `status.json`
- 日志：运行目录中的 `logs/`
- 自动启动配置：`${LOCAL_HOME}/Library/LaunchAgents/local.lyc.reports.*.plist`
- 本目录的 `install.py` 是本次恢复的一次性安装记录，遇到既有安装会拒绝覆盖。不要直接重复运行。

更新原始报告不会自动修改已托管的快照。如需发布新版本，应先备份快照，再将完整网页及相关素材同步到对应端口目录，并重新验证。

## 验证与恢复

在此电脑的终端中运行完整检查（发现当前网络 IP 后，验证四个页面、所有原始文件的 HTTP 内容哈希、主机名和自动启动注册）：

```bash
/usr/bin/python3 '${LOCAL_HOME}/Library/Application Support/LocalReportHosting/verify.py'
```

手动触发一次健康检查：

```bash
/usr/bin/python3 '${LOCAL_HOME}/Library/Application Support/LocalReportHosting/maintenance.py'
```

重启单个报告（示例为会员页；其他端口替换 8790）：

```bash
/bin/launchctl kickstart -k gui/501/local.lyc.reports.8790
```

重新公告主机名：

```bash
/bin/launchctl kickstart -k gui/501/local.lyc.reports.bonjour
```

## 本次验收

- 四个页面通过 `127.0.0.1`、当前局域网 IP 和 `lycdeimac.local` 返回 HTTP 200。
- 用户已确认 `http://LAN_HOST:8790/` 可访问，随后确认当前设备也可打开 `http://LAN_HOST:8790/`。
- 2026-11-20 再次验收：服务器的四个页面和 109 个文件仍全部通过；用户确认公司 Wi-Fi 手机上的会员页 IP 链接可打开、主机名链接打不开，故手机访问说明已改用 IP。
- 所有 109 个托管文件的 HTTP 内容 SHA-256 与原文件一致。
- 同时强制终止四个服务进程后，launchd 均自动启动新进程。
- 暂停会员页进程使其无响应后，健康检查发现超时并将其替换为新进程。
- 卸载并从磁盘 plist 重新加载会员页服务成功，验证配置不依赖当前终端进程。
- 系统的防自动休眠断言已确认生效。

没有执行整机重启或改变网络 IP；不把模拟故障测试等同于一个月的实际运行记录。

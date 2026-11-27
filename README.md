# sing-box-manager

Linux 上的中文终端管理脚本。安装面板后，输入 `sudo sing-box` 打开菜单；root 用户直接输入 `sing-box`。管理命令与官方核心使用不同路径，保留官方命令透传。

## 功能

| 菜单 | 功能 | 行为 |
|---|---|---|
| 1 | 安装 sing-box | 首次安装官方最新稳定核心；已安装时提示使用更新选项 |
| 2 | 卸载 sing-box | 停止并禁用服务，删除核心及 unit，保留面板、配置和备份 |
| 3 | 启动 | 检查配置后启动，并检查服务状态 |
| 4 | 开机自启（开启/关闭） | 子菜单选择开启或关闭自启，当前运行状态不变 |
| 5 | 重新启动 | 检查配置后重启，并检查服务状态 |
| 6 | 禁用 | 立即停止服务，同时关闭开机自启 |
| 7 | 查看日志 | 显示最近 100 行服务日志 |
| 8 | 添加配置 | 协议向导、导入单个入站或导入完整 JSON |
| 9 | 查看配置 | 配置列表及完整分享链接、完整 JSON、客户端信息、配置检查 |
| 10 | 更新 sing-box 核心 | 独立更新已安装的核心，保留现有配置，失败时尝试回滚 |
| 11 | 修改配置 | 编辑已有节点，校验并备份，按需重启，失败时恢复配置和连接信息 |
| 12 | 删除配置 | 确认后删除节点及连接信息，阻止删除仍被引用的节点，失败回滚 |
| 13 | 配置维护 | 成套备份、列表、恢复、批量客户端导出、只读诊断 |
| 14 | 更新面板脚本 | 获取 GitHub 最新脚本，检查并备份旧版后替换，成功后重新载入菜单 |
| 15 | TCP 调优与 BBR | 管理系统 TCP BBR、MTU 探测与缓冲上限，以及 Hy2/TUIC 的 QUIC BBR |
| 16 | 关闭 TCP BBR（恢复开启前设置） | 使用本面板的开启记录恢复原算法、默认队列及原配置文件状态，失败回滚 |
| 17 | 安装/打开 ACME 证书菜单 | 首次安装 acme-script 菜单，已安装时直接进入；退出后返回本面板 |
| 18 | 入站多用户管理 | 同一入站添加/删除独立认证用户、按用户导出；原端口、TLS 和其他用户保留 |
| 19 | 出站 IP 优先级 | 开启 IPv6 优先、改为 IPv4 优先，或查看当前默认策略 |
| 20 | 出站节点管理 | 添加/导入出站，按入站或单个用户绑定、解除及查看绑定 |

面板是交互式终端程序，没有 Web 服务、数据库或常驻面板进程。

## 系统要求

- Linux，Bash 4 或更新版本，**正在运行的 systemd**。
- x86_64 / amd64 或 aarch64 / ARM64。
- 管理操作使用 root 或 sudo；安装核心时能访问 GitHub API 和官方 Release 下载地址。
- 依赖安装分支包括 Debian / Ubuntu 的 `apt-get`、RHEL 系的 `dnf` / `yum`、openSUSE 的 `zypper`、Arch 的 `pacman`。这是支持的安装路径，不代表每个发行版均完成真机验证。
- 依赖包括 `curl`、`jq`、`awk`、`python3`、`tar`、`gzip`、`sha256sum`、`flock`、`ss`、`openssl` 和 CA 证书；缺少时尝试由上述包管理器安装。注释保留使用内嵌的 Python 3 标准库代码，不需要安装 pip 包或额外脚本文件。

**不支持 Alpine / OpenRC、OpenWrt，以及未启用 systemd 的容器或 WSL。** 不自动接管其他脚本或包管理器已安装的 sing-box。

## 首次使用：直接下载运行

本项目采用 MIT 许可证。仓库公开后，下面的命令可直接在 Linux 服务器上下载并运行，无需登录 GitHub。请在可写目录中执行，使用 `bash` 运行。

### 下载、安装面板并打开菜单

```bash
curl -fL --retry 3 \
  https://raw.githubusercontent.com/1622663850/sing-box-manager/main/sing-box-manager.sh \
  -o sing-box-manager.sh && \
sudo bash sing-box-manager.sh setup && \
sudo sing-box
```

已经使用 **root** 登录时，可以直接复制这一行：

```bash
curl -fL --retry 3 https://raw.githubusercontent.com/1622663850/sing-box-manager/main/sing-box-manager.sh -o sing-box-manager.sh && bash sing-box-manager.sh setup && sing-box
```

`setup` 安装或更新面板脚本及必要依赖，核心由菜单 **1** 安装。首次使用顺序：**1 安装核心 → 8 添加配置 → 3 启动 → 4 开机自启 → 1 开启**。以后输入 `sudo sing-box` 打开菜单，root 用户直接输入 `sing-box`。

如果提示没有 `curl`，Debian / Ubuntu 可先执行 `sudo apt-get update && sudo apt-get install -y curl ca-certificates`；使用 DNF 的系统可先执行 `sudo dnf install -y curl ca-certificates`。

下载命令使用 `&&` 串联，下载失败时不会继续执行脚本。脚本需要复制自身到面板入口，因此以上命令先保存为本地文件，再执行该文件。

### 使用 Git 克隆

```bash
git clone https://github.com/1622663850/sing-box-manager.git
cd sing-box-manager
sudo bash sing-box-manager.sh setup && \
sudo sing-box
```

也可以[直接下载脚本](https://raw.githubusercontent.com/1622663850/sing-box-manager/main/sing-box-manager.sh)，上传到服务器后运行。首次安装的基础配置不含入站，需要添加配置后才有可连接的节点。

## 添加与查看配置

v1.26.5 起，添加、修改、删除、备份恢复等操作的 Y/N 确认会提示 **默认 Y，回车确认**。输入 `n` 可取消。彻底卸载使用 `DELETE` 确认。

执行 `sudo sing-box add` 或选择菜单 8：

v1.19.0 起，**所有协议向导新增节点，以及添加子菜单 5 / `sing-box add-file` 追加单个 inbound JSON**，在完整配置校验并保存成功后，会自动启动尚未运行的 sing-box；原先已运行则继续重启以加载新增节点。启动后检查服务健康，失败时回滚配置、连接元数据及 QUIC BBR 恢复记录，并回到原先未运行的状态。取消、非法配置或名称/端口冲突不会启动服务；开机自启设置保持不变。

向导输入支持 Backspace、Delete、左右光标编辑；输错整行可按 Ctrl+U 清空，直接回车使用提示中的默认值。

v1.10.1 起，“查看配置”“配置维护”和“开机自启”菜单中的操作完成、取消或报错后，按回车仍留在当前子菜单。只有选择 **0** 才返回上一级：“配置维护”从“查看配置”进入时返回“查看配置”，从主菜单进入时返回主菜单；返回上一级无需再额外按回车。

v1.11.0 起，新建配置和新增节点采用 **2 空格缩进、多行 JSON 排版**，方便直接编辑文件。已有文件可通过 **主菜单 9 → 9. 格式化配置文件（保留注释）**，或 `sudo sing-box format-config` 整理。格式化前自动备份原文件，保留 `//`、`/* ... */` 注释、字符串及数字原写法、字段顺序和全部配置值；先通过核心校验，再原子替换文件。只调整空白和缩进，不重启服务，不修改客户端连接信息；失败时恢复原文件，已格式化的文件不重复写入或备份。普通编辑仍保留未修改部分的原有排版，完整导入仍保留导入文件原文。

v1.12.0 起，**修改配置、删除配置、选择客户端导出**均显示“序号、名称、协议、端口”，输入序号即可选中对应节点；配置列表也显示相同顺序的编号。输入 **0** 返回，也可直接输入普通配置名。纯数字名称需输入 `name:123` 或 `name:0`，避免与序号及返回操作混淆；列表发生变化时取消选择，重新进入后再操作。修改和删除的原有确认、引用保护、备份及失败回滚继续生效。

命令行已有参数仍按配置名解释，例如 `sing-box edit 2` / `sing-box delete 2` 指名称为 `2` 的节点；不带名称时打开编号选择，避免脚本命令在升级后操作到不同节点。

1. **VLESS + TCP + REALITY + Vision**：自动生成 UUID、密钥及 short ID；填写握手域名和监听端口。
2. **VLESS + WebSocket，无 TLS**：自动生成 UUID；填写端口和 WS 路径。
3. **VLESS TCP，无 TLS**：自动生成 UUID；填写监听端口。
4. **Shadowsocks 2022**：使用 `2022-blake3-aes-128-gcm`，自动生成随机密钥。
5. **导入单个 inbound JSON**：追加至现有 `.inbounds`，保留其他配置；检查名称、端口冲突。
6. **导入完整 JSON**：交互确认后替换当前主配置，保留旧配置备份。
7. **Hysteria 2**：自动生成密码，使用 UDP 和 TLS；可选 Salamander 混淆，向导默认开启 QUIC BBR。
8. **TUIC**：自动生成 UUID 和密码，使用 UDP 和 TLS；向导默认开启 QUIC BBR。
9. **AnyTLS**：自动生成密码，使用 TCP 和 TLS。
10. **VLESS + gRPC + TLS**：自动生成 UUID，填写 gRPC 服务名及证书信息。
11. **VMess + TCP**：自动生成 UUID，使用 AEAD（alterId 为 0），不额外启用 TLS。
12. **VMess + TCP + TLS**。
13. **VMess + WebSocket**：填写 WS 路径，不额外启用 TLS。
14. **VMess + WebSocket + TLS**。
15. **VMess + gRPC + TLS**：填写 gRPC 服务名。
16. **VLESS + gRPC + REALITY**：填写 gRPC 服务名及支持 TLS 1.3 / HTTP/2 的握手域名；自动生成 UUID、密钥及 short ID，**不启用 Vision**。
17. **VLESS + WebSocket + TLS**：自动生成 UUID，填写 WS 路径、TLS 域名及证书信息；支持选择 ACME 已申请证书，生成客户端 JSON 和完整分享链接，不启用 Vision。入口为主菜单 **8 → 17**，修改已有节点沿用主菜单 **11**。
18. **VLESS + TCP + TLS**：自动生成 UUID，填写 TLS 域名及证书信息；支持选择 ACME 已申请证书、修改配置、生成客户端 JSON 和完整分享链接。使用普通 TCP 和 TLS，不启用 REALITY 或 Vision，无需填写 WS 路径或 gRPC 服务名。入口为主菜单 **8 → 18**。

普通 TLS 模板需要已有的证书域名/IP、服务器上的证书（建议完整证书链）及无口令私钥绝对路径。证书文件可使用 `.pem`、`.cer`、`.crt` 扩展名，私钥通常使用 `.key` 扩展名；证书和私钥的文件内容都必须为 PEM 格式，扩展名不代表实际编码格式。向导检查文件可读性、证书有效期、域名/IP 匹配和密钥配对，随后使用真实核心校验完整配置；失败时不写入配置。客户端导出默认验证证书，不设置 `insecure`。使用自签证书或私有 CA 时，须在客户端另外配置可信证书；分享链接不会包含证书或私钥，也不能代替证书信任配置。证书签发和续期仍由用户管理。

v1.15.0 起，**添加 Hysteria 2（主菜单 8 → 7）或修改已有 Hy2 节点**时，可选择 **1 不启用、2 Salamander、0 取消**。新增默认不启用；已有节点默认保留原设置。混淆密码输入不回显，新启用时回车自动生成，已启用时回车保留，输入 `@new` 可重新生成；为兼容官方 Hysteria 客户端，密码至少需要 4 个 UTF-8 字节。修改时选择不启用会删除 `obfs`，其余配置继续保留原有注释和排版。混淆密码与连接认证密码独立。

服务端和客户端 JSON 均保存 `obfs: {"type":"salamander","password":"…"}`，完整分享链接携带 `obfs=salamander` 和经 URL 编码的 `obfs-password`，遵循 [Hysteria 官方 URI 格式](https://v2.hysteria.network/docs/developers/URI-Scheme/)。启用、关闭或更换混淆密码后，需要重新导入链接或同步客户端设置，两端须一致。已有节点不会因面板升级而自动开启混淆；不支持的混淆类型或额外字段会拒绝向导编辑和导出，避免静默丢失设置。混淆不替代 TLS，证书选择及校验规则保持不变。

v1.9.0 起，新增和修改常规 TLS 模板时，填写 SNI 后可直接选择已申请的 ACME 证书，自动填写证书链和私钥路径；v1.13.0 新增 VLESS + WebSocket + TLS，v1.14.0 新增 VLESS + TCP + TLS 后共支持 **9 种常规 TLS 模板**。只读识别 `/root/.acme.sh/<域名>_ecc/fullchain.cer` + `<域名>.key`（ECC）、`/root/.acme.sh/<域名>/fullchain.cer` + `<域名>.key`（标准/RSA），以及证书菜单默认部署的 `/root/cert.crt` + `/root/private.key`。优先提供完整证书链，不自动回退到单张域名证书。

列表仅显示与当前 SNI 匹配、在有效期内且私钥配对的候选，选择后再次校验。泛域名证书需填写其覆盖的实际子域名作为 SNI。输入 **M** 可手动填写其他路径；修改时默认 **0** 保留当前路径，新增时 **0** 取消本次配置；没有匹配候选时直接进入手动输入。扫描不读取或执行 ACME 的账户配置、DNS 凭据、续期命令或 hook，不复制证书/私钥、不修改签发续期设置；选择只保存文件路径，后续续期及服务证书重新加载仍按原有部署方式管理。REALITY 模板不需要本地证书，因此不显示此选择。

Vision 只用于此处的 TCP + REALITY 模板；gRPC + REALITY 不设置 `flow`。gRPC 服务名须为 1–128 位字母、数字、点、短横线或下划线，并以字母或数字开头，两端须一致。

v1.4.1 起，主配置和配置导入支持字符串之外的 `//` 单行注释和 `/* ... */` 块注释；字符串内的 `https://`、`//`、转义引号和反斜杠会完整保留。其余部分仍须符合 JSON 语法，不支持尾随逗号、单引号或未闭合的块注释。单入站导入文件应是包含 `type`、`tag`、`listen_port` 的一个对象，完整配置应是完整对象。相对文件路径按服务工作目录 `/var/lib/sing-box-manager` 解析，证书等文件建议使用绝对路径。

v1.4.2 起，修改并保存配置也会保留原注释和排版：修改端口、UUID、密码等字段时，只替换对应的值；其余字段的 `//`、`/* ... */` 注释、空格、换行和转义写法保持原样。新增节点保留已有节点的注释，删除节点时该节点内部的注释随节点删除，其余节点保留。新插入的内容使用 JSON 排版。保留处理失败或结果与目标数据不一致时拒绝保存，不会静默去掉注释。保存仍先备份、检查完整配置并在失败时回滚。

成套备份增加配置原文 `config_source`，恢复时核对它与配置数据一致后还原注释和排版；没有该字段的旧备份仍能恢复配置数据，但无法找回旧备份未保存的注释。显式导入完整配置以传入文件为准，保留导入文件自身注释，不合并旧配置的注释。启动、重启、检查、列表、导出和无变化保存同样保留原文件。核心始终另外检查最终原始配置，注释保留不会绕过核心校验。

向导可填写客户端连接用的公网 IP / 域名；填入后显示客户端 outbound JSON 和分享链接，也可稍后查看：

```bash
sudo sing-box info
sudo sing-box client my-node
sudo sing-box client my-node example.com
sudo sing-box add-file /root/inbound.json
sudo sing-box import /root/config.json
sudo sing-box validate
sudo sing-box format-config         # 整理实际配置文件；先备份，保留注释，不重启服务
```

客户端导出支持上述协议向导生成的配置，提供 sing-box outbound JSON 和分享链接（VMess 为 Base64 JSON 链接）。不同客户端对协议及链接格式的支持有差异，以生成的 sing-box JSON 为准。其他导入配置不保证能导出；超出模板的 TLS、传输或认证设置会被拒绝导出。导入的 REALITY 节点若没有对应公钥元数据，将拒绝生成不完整客户端信息。导出的 JSON 是 **outbound 对象**，应放入客户端完整配置的 `outbounds` 数组。

“查看配置 → 1. 配置列表和完整分享链接”会按配置名称显示可整行复制的分享链接，供其他客户端导入。地址优先级为：命令显式传入的地址 → 单个配置保存的地址 → 全局默认地址 → Hysteria 2 当前配置的 `tls.server_name`。因此 Hysteria 2 没有单独填写公网 IP/域名时，可直接用证书域名生成链接；这个域名需解析到实际服务器。REALITY 仍需配置对应的公钥，缺失或过期的连接元数据不会被复用。分享链接含连接凭据，请妥善保管。

通过“查看配置 → 5. 设置默认公网 IP/域名”统一设置一次，已有和新增配置在未指定独立连接地址时都可使用；不修改服务端监听配置，无需重启服务。也可直接运行：

```bash
sudo sing-box server example.com     # 设置默认域名，也可以填写公网 IP
sudo sing-box server                 # 交互设置，回车保留当前值
sudo sing-box server -               # 清除全局默认地址
```

新增配置时默认显示全局地址；未设置全局地址的 Hysteria 2 显示证书域名作为默认值。选项 3 临时输入的地址不会修改已保存的连接信息。

## 修改已有配置

主菜单选择 **11. 修改配置**，或“查看配置 → 6. 修改配置”，也可运行：

```bash
sudo sing-box edit                 # 列出配置并选择名称
sudo sing-box edit my-node         # 直接编辑指定节点
```

支持当前所有向导模板，按原协议显示相关字段：名称、监听端口、UUID/密码/PSK、WebSocket 路径、gRPC 服务名、TLS 域名和证书/私钥路径、REALITY 握手域名、密钥重新生成、short ID、Snell 混淆/模式，以及客户端连接地址。回车保留原值；UUID、密码和 short ID 输入不回显，输入 `@new` 可重新生成。REALITY 私钥不直接显示，通过选择“重新生成”同步更新密钥对。客户端地址输入 `-` 可清除节点独立地址，恢复使用全局默认地址或 Hy2 的 SNI 回退。

保存前会确认并校验完整配置。名称或端口与其他节点冲突时拒绝保存；沿用自身端口不会被误判为冲突。仅修改客户端地址不会重启服务；服务端配置改变时，运行中的服务会自动重启，原本停止的服务保持停止。配置和连接元数据一起备份，写入或重启失败时尝试恢复，更新成功后配置列表中的分享链接同步变化。

编辑保留其他节点、节点顺序及未编辑字段，不切换协议类型。原名称被路由或其他配置引用时拒绝直接改名；复杂或超出向导范围的导入配置请使用完整 JSON 导入。多用户入站先按序号选择用户，UUID/密码仅修改该用户，其他用户保留；端口、传输、TLS、REALITY 密钥、混淆和 QUIC BBR 属于共享字段，对所有用户生效。取消编辑不写入配置。修改认证或传输参数后，请重新导入对应分享链接，并按需调整云安全规则。

## 同一入站添加多个用户

v1.26.6 起，手动从 JSON 删除入站用户后，可直接用 **18 → 2 添加用户**。保存时会同步清理本面板记录的失效用户绑定和对应路由，并更新连接信息。即使删到零用户，也可重新添加。需要原 `flow` 的 TCP REALITY 入站会从匹配的旧快照获取；无快照时需先手动补回原 `flow`。其余用户、外部路由和 QUIC BBR 恢复资料沿用现有配置。若同时手动更改了绑定用户的身份或其他入站设置，面板会提示核对，避免继承错误的绑定。

v1.20.0 起，主菜单 **18. 入站多用户管理** 支持 VLESS、VMess、Hysteria 2、TUIC、AnyTLS：同一入站共用监听端口及 TLS，每位用户使用独立 UUID/密码。[sing-box VLESS 用户字段](https://sing-box.sagernet.org/configuration/inbound/vless/#users)及 [Hy2 用户字段](https://sing-box.sagernet.org/configuration/inbound/hysteria2/#users)对应服务端的 `users` 数组。当前 Shadowsocks 2022 单密码模板保持原有行为，不自动转换成多用户密钥格式。

子菜单 **1** 查看用户序号和名称（不显示凭据），**2** 添加用户，**3** 删除用户，**4** 按用户导出客户端 JSON/分享链接，**5** 修改入站与所选用户认证，**0** 返回。新用户名使用字母、数字、短横线或下划线；UUID/密码支持隐藏输入和随机生成。重复认证、重复非空用户名、不一致的 VLESS flow 或不支持的字段会被拒绝，不能删除最后一个用户。VLESS REALITY Vision 的新用户继承原 flow；VMess 保持 AEAD `alterId=0`。

新增用户成功后，原来未运行的服务自动启动；运行中的服务会短暂重启。编辑、删除用户保持原运行状态；所有变更先校验、备份并同步连接元数据，失败回滚，保留其他用户、JSONC 注释及 QUIC BBR 恢复记录。更新面板不会自动给现有入站增加用户。

“配置列表和完整分享链接”与批量 `export links/base64/json` 会导出每一位用户，不再只导出第一位；JSON 的多用户 outbound 标签包含入站名称和用户序号，原单用户标签不变。单次导出多用户节点时须明确用户序号，交互终端可选择，非交互调用不会猜测第一位。

```bash
sudo sing-box users my-node               # 终端中打开用户菜单；非交互时只列用户
sudo sing-box user-add my-node            # 添加独立认证用户，交互确认后保存
sudo sing-box user-delete my-node         # 按序号删除用户，至少保留一人
sudo sing-box client my-node example.com 2 # 导出第 2 位用户
sudo sing-box client my-node example.com all # 导出全部用户
```

分享链接和客户端 JSON 含连接凭据，请妥善保管；用户名不代替连接认证。流量配额、到期策略和独立管理面板账号不在本次多用户功能范围内。

**修改已有配置**时，服务正在运行则保存成功后自动重启；新配置启动失败会尝试恢复旧配置和服务。原本停止则保持停止。新增节点的自动启动规则见“添加与查看配置”；删除、完整配置替换和备份恢复继续保留原运行状态。

## 删除、备份恢复、批量导出与诊断

v1.4.0 增加主菜单 **12/13**，也可从“查看配置 → 7/8”进入。命令示例：

```bash
sudo sing-box delete my-node                   # 确认后删除单个节点
sudo sing-box backup                           # 输出新建成套备份的绝对路径
sudo sing-box backups                          # 列出成套备份
sudo sing-box restore /root/my-backup.json      # 确认后恢复本面板成套备份
sudo sing-box export links /root/nodes.txt      # 一行一个完整分享链接
sudo sing-box export base64 /root/nodes.b64     # Base64 编码的链接集合
sudo sing-box export json /root/outbounds.json # {"outbounds":[...]}，保留节点名称
sudo sing-box diagnose                         # 只读诊断，发现问题返回非零
```

删除仅移除指定节点，保留其他节点和顺序；若节点名称被路由或其他配置引用则拒绝操作。删除最后一个节点后配置仍可存在，但不再提供代理入站。删除和恢复都要求终端确认，运行中的服务在配置改变时会短暂重启。

**成套备份**为权限 `600` 的 JSON，位于 `/var/lib/sing-box-manager/backups/bundle-*.json`，包含完整服务端配置、全部节点连接元数据和默认连接地址。新增、删除、恢复操作会先生成一致备份；写入、重启或中断失败时恢复原配置与连接信息。备份含认证信息和 REALITY 私钥，不能公开上传。它**不包含外部 TLS 证书/私钥文件、核心二进制、systemd unit、云规则或定时任务**：跨机恢复必须另行安全保留证书文件并放回原路径，先安装兼容核心。旧版自动保存的单个配置 JSON 仍使用 `sing-box import` 导入，不等同于成套恢复；不会自动删除旧备份。

批量导出默认采用各节点独立地址、全局地址以及 Hy2 SNI 的已有优先级，任何节点无法导出时整个操作失败，不生成缺少节点的文件。输出必须为尚不存在的绝对路径，文件权限为 `600`，不会覆盖已有文件。JSON 是 **outbound 集合**，需要合并到客户端配置，不是完整可直接启动的客户端文件；Base64 是静态链接集合，不创建公网订阅服务，客户端是否支持这种文件格式需另行确认。

只读诊断聚合版本、核心配置校验、运行状态、各节点 TCP/UDP 本机监听、TLS 域名/有效期/密钥配对、14 天到期提醒、系统 CA 证书链验证及客户端导出检查。诊断不打印节点密码、UUID、私钥或分享链接，不自动修改防火墙。系统 CA 验证失败可能是缺中间证书，也可能是自签/私有 CA；不会把这种情况直接判为服务不可用。本机监听不能证明云安全规则已放通，也不能代替真实客户端测试。

### 网络配置

- 在云安全组和服务器防火墙放行所选监听端口。VLESS、VMess、AnyTLS 使用 TCP，Hysteria 2 和 TUIC 使用 UDP，Shadowsocks 使用 TCP 和 UDP；脚本不自动修改防火墙。v1.20.1 起，新增、单个 JSON 导入和修改配置按监听协议检查端口：例如 Hy2 使用 UDP 443，VLESS + REALITY 可以同时使用 TCP 443；相同协议的同号端口仍拒绝。Shadowsocks 默认同时占用 TCP/UDP，显式设置 `network` 时按该设置检查。名称仍必须唯一；不同监听地址下的同协议同端口仍按保守方式拒绝。
- WS / TCP 的“无 TLS”模板不提供传输层加密，可用于已有安全隧道或由反向代理提供 TLS 的部署；客户端必须与实际部署一致。
- REALITY 握手域名由使用者选择，需从服务器访问并适合 TLS 1.3 握手；配置检查不能代替实际连接验证。
- Shadowsocks 2022 客户端与服务器需保持实际时钟同步，不要求使用相同的显示时区。
- 当前没有 TLS 证书自动申请、续期或反向代理自动配置功能。

## 常用命令

```bash
sudo sing-box                     # 中文面板
sudo sing-box install             # 首次安装官方最新稳定核心
sudo sing-box install 1.14.3       # 首次安装指定正式版本，版本号仅作示例
sudo sing-box update              # 独立更新到官方最新稳定核心
sudo sing-box update-panel        # 更新本项目面板脚本到 GitHub main 最新版本，自动备份
sudo sing-box bbr-status          # 只读查看当前 TCP 算法、默认 qdisc 和已注册算法
sudo sing-box bbr                 # 确认后启用系统 TCP BBR，并写入持久化配置
sudo sing-box bbr-disable         # 确认后恢复本面板开启 BBR 前的参数及配置
sudo sing-box quic-bbr            # 选择 Hy2/TUIC 节点，确认后备份并启用 QUIC BBR
sudo sing-box quic-bbr my-hy2      # 直接选择指定名称；数字参数仍是名称
sudo sing-box quic-bbr-status     # 查看 Hy2/TUIC 的协议内部拥塞控制状态
sudo sing-box quic-bbr-disable    # 选择节点，恢复开启 QUIC BBR 前的实际设置
sudo sing-box quic-bbr-disable my-hy2
sudo sing-box acme                # 安装/打开 acme-script 证书管理菜单
sudo sing-box update 1.14.3        # 将已安装核心更新为指定正式版本，版本号仅作示例
sudo sing-box start               # 启动，不更改开机自启设置
sudo sing-box enable              # 开机自启，不立即启动
sudo sing-box disable-autostart   # 只关闭开机自启，不停止当前服务
sudo sing-box restart             # 重新启动
sudo sing-box disable             # 停止并关闭开机自启
sudo sing-box stop                # 仅停止，保留开机自启设置
sudo sing-box status              # 状态与版本
sudo sing-box log                 # 最近 100 行日志
sudo sing-box log --follow        # 持续日志，Ctrl+C 退出
sudo sing-box help                # 命令帮助
```

v1.10.0 起，主菜单 **4. 开机自启（开启/关闭）** 提供 **1 开启、2 关闭、0 返回**。两项操作都保留当前运行状态：开启自启不会立即启动，关闭自启不会停止正在运行的节点。原菜单 **6. 禁用** 和 `sing-box disable` 继续用于停止服务并关闭自启；只关闭自启使用 `sing-box disable-autostart`。

原生命令透传示例：

```bash
sing-box version
sing-box generate uuid
sudo sing-box check -c /etc/sing-box/config.json
sudo sing-box core help
sudo sing-box core run -c /root/another-config.json
```

`core`（或 `bin`）后面的参数直接交给核心。`core run` 会在前台运行独立进程；使用已有服务的端口前先停止服务。

## 安装保护与文件位置

安装从 SagerNet 官方 Release API 获取指定架构文件及 SHA256 digest。下载地址必须匹配官方仓库，摘要校验通过后才执行核心；发行文件缺少可用摘要时拒绝安装。升级前检查现有配置与新核心是否兼容，安装失败时尝试恢复原核心及服务文件。

发现其他安装方式的命令、配置目录、服务或 service override 时拒绝覆盖。请先用原管理方式备份和卸载，再使用本脚本。修改操作使用文件锁，配置写入采用临时文件检查和原子替换。

| 路径 | 用途 |
|---|---|
| `/usr/local/bin/sing-box` | 面板脚本入口 |
| `/usr/local/lib/sing-box-manager/sing-box` | 官方核心 |
| `/usr/local/lib/sing-box-manager/.managed` | 管理标记 |
| `/etc/sing-box/config.json` | 实际服务配置 |
| `/etc/systemd/system/sing-box.service` | systemd unit |
| `/var/lib/sing-box-manager/clients/` | 向导节点连接元数据 |
| `/var/lib/sing-box-manager/backups/` | 配置、卸载及更新备份 |

配置 JSON、连接元数据、配置备份权限为 `600`，配置和状态目录权限为 `700`。完整配置及连接信息包含凭据；请勿提交真实 UUID、密码、私钥、备份到仓库。日志由 systemd journal 管理。

### 卸载与彻底清理（v1.25.0）

主菜单 **2. 卸载 sing-box** 或 `sudo sing-box uninstall` 可选择：

- **1. 仅卸载核心和服务**：停止服务、关闭自启并移除核心及 unit；面板、节点配置、连接信息和备份保留，方便重新安装。
- **2. 彻底卸载**：删除 `/usr/local/lib/sing-box-manager`、`/usr/local/bin/sing-box`、`/etc/sing-box`、`/var/lib/sing-box-manager` 和本面板 unit，包含所有节点、默认地址及面板备份。v1.26.4 起，自动将已验证的 `sing-box-manager.sh` 加入删除清单，检查当前运行的脚本、当前目录、`/root/sing-box-manager.sh` 和 `/root/sing-box-manager/sing-box-manager.sh`。其他位置可输入绝对路径追加。确认后仅删除清单中的脚本文件，源码仓库里的其他文件保留。完成后退出面板。
- **0. 返回**：不卸载。

也可执行 `sudo sing-box uninstall --purge` 直接进入彻底卸载确认。界面先列出删除路径，只有输入大写 **DELETE** 才执行；其余输入取消。此操作不可撤销，需要保留的节点或备份请先另行导出至删除清单之外。

v1.26.3 起，彻底卸载会**撤销本面板的 TCP BBR 设置**：有有效开启前记录且当前设置未被外部修改时，恢复原 TCP 算法、默认队列以及原持久化文件状态；原来没有 `/etc/sysctl.d/99-sing-box-manager-bbr.conf` 时删除该文件，原来已有时恢复其内容和权限。原来就使用 BBR 时恢复后仍为 BBR，不会强制切换为 CUBIC。此操作影响整机默认 TCP 设置，也可能影响 Xray 等其他服务，确认界面会明确提示；仅卸载核心的选项仍保留 BBR。

恢复记录缺失或损坏时，仍继续彻底卸载，只删除确认属于本面板且仅含 BBR 两项参数的专属 sysctl 文件，不猜测或覆盖当前运行参数；其他程序的文件和含其他设置的文件保留并提示。有效记录但恢复失败时，尝试将过滤后的恢复资料另存至 `/var/lib/sing-box-manager-bbr-recovery-时间-随机值/`（目录 `700`、文件 `600`），再清理本面板的专属文件并继续卸载；资料另存失败也不阻止卸载。恢复成功时不再创建外部恢复目录。旧版卸载留下的恢复目录不会自动删除；如果开启前记录已经丢失，无法保证准确恢复原算法和默认队列。

ACME 菜单、目录外的证书与私钥、Xray、系统日志及其他程序保留；放在 `/etc/sing-box` 内的文件属于上述删除范围。卸载拒绝路径被改到其他位置、符号链接或子挂载点、非本面板的入口与 unit。无法停止服务时不删除文件。

## ACME 证书菜单

v1.8.0 起选择主菜单 **17. 安装/打开 ACME 证书菜单**，或运行 `sudo sing-box acme`，接入 [1622663850/acme-script](https://github.com/1622663850/acme-script)。首次从该仓库 `main` 分支下载 `acme_cf_token.sh`，校验 GitHub 响应、大小、Git Blob 摘要、项目标识及 Bash 语法，然后打开其菜单。v1.12.2 起还校验 `persistent-menu-v1` 返回契约，安装至 `/root/acme-script/acme_cf_token_menu_v1.sh`（权限 `700`）；旧的 `acme_cf_token.sh` 保留不动，不重新安装证书核心。再次进入直接使用已安装的新菜单文件，不重复下载或自动更新。

如果 `/root/acme_cf_token.sh` 已是同一项目、支持该返回契约且通过检查，则直接使用该文件；其他来源或旧版的同名脚本保留不动，在独立目录安装新版菜单组件。专属新版路径中的无效文件或符号链接会拒绝使用及覆盖。下载、检查或首次写入失败时不执行脚本，写入期间失败或中断会清理未完成的安装。

本入口安装的是证书管理**菜单脚本**，不会自动重新安装已有的 `/root/.acme.sh`，也不会自动申请证书、修改续期任务、证书文件或 sing-box 配置。请在证书菜单中选择所需操作；底层 acme.sh 的官方/代理安装及证书申请流程由该项目提供，第三方代理仅在你主动选择时使用。证书菜单作为独立 Bash 进程运行，进入前释放 sing-box 管理锁。v1.12.2 起，正常完成、取消安装、无效输入、操作返回非零或内部 `exit` 后，均按回车回到 **ACME 主菜单**，不会自动重试操作。只有主菜单选择 **0** 才正常返回 sing-box；终端输入结束或进程中断仍会结束交互。主菜单正常退出返回 `0`，不再把失败退出码作为返回 sing-box 的信号。

## 开启 TCP BBR

v1.6.0 起支持系统 TCP BBR；v1.16.0 起从主菜单 **15 → 1. 开启系统 TCP BBR** 进入，也可执行 `sudo sing-box bbr`。先显示内核及当前参数，确认后才加载所需模块、修改系统设置。只读检查使用 `sudo sing-box bbr-status`。部署或更新面板本身不会自动启用 BBR。

**15 → 5. 整机 TCP 调优** 可查看 BBR、队列和 TCP 状态，开启 MTU 黑洞探测，并按需提高 TCP 自动收发缓冲上限。缓冲区输入 `0` 保持现有值，输入 `1` 至 `32` 表示 MiB。保存前会显示具体改动，两套面板使用同一份调优及恢复记录。若要撤销，请在任一面板的 TCP 调优子菜单选择恢复。调优思路参考 [tcp-dashboard](https://github.com/666shen/tcp-dashboard)。

v1.7.0 起增加主菜单 **16. 关闭 BBR（恢复开启前设置）**，也可执行 `sudo sing-box bbr-disable`。成功开启时，通过权限为 `600` 的 `/var/lib/sing-box-manager/bbr-active` 关联开启前备份；重复开启不会覆盖原恢复记录。关闭前显示将恢复的 TCP 算法和默认队列，确认后备份当前状态，再恢复开启前的参数；原来没有专属配置文件时删除本面板新建的文件，原来存在时恢复其完整内容及权限。成功后清除活动恢复记录，历史备份保留。关闭失败或中断会恢复到关闭操作前的状态，并保留恢复记录以便重试。

关闭恢复的是开启前的实际状态，不强制改为 CUBIC：如果原来已经使用 BBR，恢复后仍为 BBR，并明确提示。外部工具启用的 BBR、v1.6.0 未关联活动记录的历史操作，以及记录损坏或备份丢失时，不会自动选择某个历史备份或猜测原值；会拒绝恢复并提示人工核对。确认期间记录、备份或当前设置发生变化也会取消操作。不会改动其他工具的 sysctl 文件；恢复原文件状态后，重启时仍按原有系统配置加载，原运行值与原持久配置本身可能并不一致。

设置仅包含 `net.ipv4.tcp_congestion_control=bbr` 和 `net.core.default_qdisc=fq`，写入 `/etc/sysctl.d/99-sing-box-manager-bbr.conf`（权限 `644`）。不会修改其他 sysctl 文件。更新前将旧参数及文件权限保存至 `/var/lib/sing-box-manager/backups/bbr-*/runtime.json`，已有本项目专属文件另保存为 `sysctl.conf`，备份权限为 `600`；写入、验证或中断失败时恢复原参数及文件。不支持的内核、模块加载受限、同名文件不属于本项目、符号链接或后续持久配置冲突时拒绝设置。已有持久化设置和运行参数都符合目标时不重复写入或备份，也不会为旧版或外部设置补造“开启前”记录。

系统会按 `sysctl.d` 同名文件优先级和加载顺序检查覆盖，并另外核对 `/etc/sysctl.conf`，以兼顾 systemd 和 procps；遇到歧义值或冲突会保守拒绝，请先人工核对。确认等待期间如果参数或文件被其他操作改动，也会取消此次设置。脚本不安装或更换内核，不下载第三方加速脚本；需要内核提供 `bbr`，未注册时尝试通过已有 `modprobe` 加载 `tcp_bbr`。失败后可能保留已加载的模块，不会强制卸载可能正在被使用的模块。

这是整台 VPS 的 **TCP 默认设置**，不能替代 Hy2/TUIC 的 UDP/QUIC 内部拥塞控制，也不承诺必然提速。已有连接及监听 socket 可能继续采用旧算法；若需让现有 sing-box 入站监听重新建立，请自行选择菜单 **5. 重新启动**，该操作会短暂中断节点连接。BBR 启用选项不会自动重启服务或重启服务器，不使用 `tc` 重建现有网卡队列；设置默认 qdisc 不等于现有网卡的 qdisc 已被替换。

### UDP / QUIC BBR

UDP 没有通用的系统级 BBR 开关。v1.16.0 起，主菜单 **15 → 2. 开启 UDP/QUIC BBR** 可按序号选择单个 Hy2/TUIC 节点；**15 → 3** 或 `sing-box quic-bbr-status` 查看状态。其他 UDP 协议不通过此选项处理，系统 TCP 参数保持不变。

Hysteria 2 会移除该节点的 `up_mbps`、`down_mbps` 带宽设置，并设置 `ignore_client_bandwidth=true`，要求客户端使用 BBR；参见 [sing-box Hy2 说明](https://sing-box.sagernet.org/configuration/inbound/hysteria2/#ignore_client_bandwidth)。默认 Hy2 未设置带宽时允许 BBR，但客户端提供带宽值时可能协商为 Hysteria/Brutal，此选项明确要求 BBR。TUIC 会设置 `congestion_control="bbr"`，支持的算法及默认值见 [TUIC 说明](https://sing-box.sagernet.org/configuration/inbound/tuic/#congestion_control)。TUIC 导出的客户端 JSON 和分享链接会同步携带 BBR 参数，修改后请重新导入客户端。

操作前确认并生成成套备份，使用原有配置修改事务校验、保留 JSONC 注释、同步连接元数据并在失败时回滚。密码、UUID、端口、TLS、证书路径和 Salamander 保持不变；运行中的 sing-box 会短暂重启，停止状态保持停止；已经启用的节点不重复写入或重启。主菜单 **16** 仅恢复系统 TCP 设置，不改动 QUIC 节点。新增节点和已有节点均不会因更新面板而自动启用或关闭此设置。

v1.17.0 起，**主菜单 15 → 4. 关闭 UDP/QUIC BBR（恢复开启前设置）** 可按序号选择节点。开启时将原字段记录在该节点权限为 `600` 的连接元数据中，并与配置一起保存；重复开启保留首次记录。关闭只恢复 Hy2 的 `up_mbps`、`down_mbps`、`ignore_client_bandwidth` 或 TUIC 的 `congestion_control`，包括字段原本缺失、显式 `null`、`0`、`false` 的区别，不统一强制 CUBIC。其后对名称、认证、端口、证书等其他字段的正常修改会保留；改名时恢复记录随节点迁移。成功恢复后清除活动记录，历史备份保留；操作失败或中断时配置、元数据和恢复记录一起回滚。

v1.18.0 起，**添加 Hy2（8 → 7）或 TUIC（8 → 8），以及通过主菜单 11 修改这两类节点**，均显示 QUIC BBR 选项：**1 开启（默认）、2 关闭/恢复原设置、0 取消**。添加和修改时直接回车均选择开启，只有保存成功才应用；更新面板本身不会更改现有节点。首次启用会同步保存恢复记录，已有记录不被重复开启覆盖；编辑时选择关闭会恢复记录中的原 QUIC 字段并清除记录，同时保留这次输入的名称、认证、端口、TLS 和混淆修改。没有恢复记录且原本未强制 BBR 时保留原设置；原本已启用但缺少记录时拒绝猜测关闭后的原值。

新建后选择不启用时，Hy2 使用原来的自动协商，TUIC 使用模板默认 `cubic`；选择默认开启后，新 Hy2 可恢复至无强制 BBR 的原始模板，新 TUIC 可恢复至 `cubic`。TUIC 的客户端 outbound JSON 和分享链接会同步 `congestion_control=bbr` 或恢复后的算法，修改后请重新导入客户端。Hy2 启用时，客户端 JSON 不设置 `up_mbps/down_mbps`，服务端通过 `ignore_client_bandwidth` 要求 BBR，详见 [sing-box 客户端说明](https://sing-box.sagernet.org/configuration/outbound/hysteria2/#up_mbps-down_mbps)；[官方 Hy2 URI 格式](https://v2.hysteria.network/docs/developers/URI-Scheme/)没有单独的 BBR 参数，分享链接保留标准认证、SNI 和 Salamander 参数，由协议协商执行服务端设置，不添加非标准的 BBR 参数。

恢复记录缺失、损坏、与当前协议不匹配，节点与元数据不同步，或 QUIC 字段已被外部改动时，拒绝猜测或覆盖。恢复前会确认并备份；如果开启前已经是 BBR，恢复后仍会是 BBR并明确提示。成套备份仍可从主菜单 **13** 恢复整套配置，但须留意备份之后的其他节点修改。

v1.16.0 或外部工具启用的旧节点没有活动恢复记录。可在核对**明确的开启前成套备份**后执行 `sudo sing-box quic-bbr-record my-hy2 /var/lib/sing-box-manager/backups/bundle-原备份.json`。只有该备份节点经 BBR 开启转换后与当前节点完全一致时才允许登记，不扫描或猜测“最新备份”，不覆盖已有记录；登记不修改节点配置、不重启服务。节点和备份不匹配时需人工核对，不能把已经开启后的备份当作开启前状态。

依据：[Linux TCP 参数](https://www.kernel.org/doc/html/latest/networking/ip-sysctl.html)、[默认 qdisc](https://www.kernel.org/doc/html/latest/admin-guide/sysctl/net.html)、[sysctl.d 优先级](https://www.freedesktop.org/software/systemd/man/latest/sysctl.d.html)。

## 卸载与更新面板

```bash
sudo sing-box uninstall       # 选择仅卸载核心或彻底卸载
sudo sing-box uninstall --purge # 展示清单并输入 DELETE，清理全部面板文件
sudo sing-box remove-panel    # 核心已卸载后，移除面板命令
```

卸载核心后仍可运行 `sing-box`，通过菜单 1 重新安装。配置、连接信息及备份始终保留；`remove-panel` 也保留这些文件和管理标记，便于恢复。它不是“删除所有数据”的操作。

**更新核心：**选择菜单 **10. 更新 sing-box**，或运行 `sudo sing-box update`。可以附加正式版本号，例如 `sudo sing-box update 1.14.3`；指定较旧版本会切换到该版本。更新会检查现有配置与新核心的兼容性，保留原运行状态及开机自启设置，失败时尝试恢复旧核心和服务文件。尚未安装核心时，更新选项会提示先安装。

**更新面板脚本：**v1.5.0 起选择主菜单 **14. 更新面板脚本** 即可一键更新，成功后自动重新载入新菜单。也可运行 `sudo sing-box update-panel`，命令结束后重新运行 `sudo sing-box` 打开菜单。菜单 **10** 继续用于更新核心。

更新通过固定的本项目 GitHub Contents API 获取 `main` 分支最新文件，校验响应、文件大小、Git Blob 摘要、脚本标识、版本号、Bash 语法和帮助入口。旧面板在替换前保存至 `/var/lib/sing-box-manager/backups/panel-时间-随机值.sh`，权限为 `600`；新入口原子替换为 `755`。如果下载、校验、检查或写入失败则保留旧版，替换期间失败或中断会尝试恢复备份。相同内容会直接提示已是最新版本，不重复备份和写入。Git Blob 摘要用于核对下载内容与 GitHub 响应的一致性，不是独立代码签名。

此操作只更新管理面板入口，保留现有服务端 JSON/JSONC 及注释、连接元数据、默认地址、核心、服务运行状态和开机自启设置；核心未安装时也能更新面板。不修改本地 Git 仓库检出的源码。面板备份可用 `sudo bash /var/lib/sing-box-manager/backups/panel-实际备份文件.sh setup` 恢复，然后重新打开面板。

尚无菜单 14 的旧版 VPS，先执行一次上面的“下载、安装面板并打开菜单”命令；之后即可在菜单中更新。菜单 1 仅用于首次安装，已存在核心时会提示改用更新选项。

## 验证与限制

仓库中的 `tests/test_manager.py` 提供离线回归测试，使用临时目录和模拟的服务命令，不在测试机器上安装服务或修改系统配置：

```bash
bash -n sing-box-manager.sh
python3 -m unittest discover -s tests -v
# 使用已取得的可信官方核心，额外检查生成的配置：
SB_TEST_CORE=/absolute/path/to/sing-box python3 -m unittest discover -s tests -v
# 用真实客户端和服务端核心测试本机回环代理转发：
python3 tests/smoke_core.py --core /absolute/path/to/sing-box
# 可选：需要 root + systemd，创建独立临时服务验证真实管理操作，完成后自动清理：
sudo python3 tests/smoke_management.py --core /absolute/path/to/sing-box
```

测试覆盖安装/更新/卸载和服务命令、14 种协议生成与编辑、客户端分享链接、TLS 检查、默认地址、文件权限、锁竞争、冲突保护和失败恢复。`tests/test_management.py` 补充成套备份、恢复、删除、批量导出、诊断、元数据事务失败与 TERM 中断恢复；离线回归用模拟的 systemctl 验证故障路径。

真实核心回环测试覆盖全部 14 种模板的 HTTP 转发；TCP REALITY Vision 与 gRPC REALITY 使用本地 TLS 1.3 目标验证握手。Hysteria 2、TUIC、Shadowsocks 2022 还通过 SOCKS5 UDP ASSOCIATE 向本机 UDP echo 目标转发并验证精确回包。TLS 客户端显式信任临时测试证书，不使用 `insecure`。

可选的 `smoke_management.py` 创建随机命名的 `sing-box-manager-smoke-*.service`，用真实核心验证新增、修改、删除和恢复后的重启、HTTP 转发，检查三种导出格式的一致性与诊断只读行为；只操作临时配置及临时 unit，不触碰生产服务。测试需要 Python 3、Bash、jq、OpenSSL，以及相应测试所需的 systemd/ss。仓库 GitHub Actions 工作流执行 Bash/ShellCheck、离线回归、真实核心协议回环测试；本轮修复静态检查问题，保留针对 trap 间接调用的局部注释。

离线服务模拟和 `sing-box check` 不能证明服务器网络、目标域名、防火墙及客户端端到端连通性。真机部署后应检查服务日志，并用实际客户端验证连接。支持范围之外的发行版和初始化系统不作兼容承诺。

## 参考与许可证

2026-10-23 对照同类开源项目，优先补齐单机终端管理的日常缺口：

| 对照功能 | 官方项目证据 | 本项目处理 |
|---|---|---|
| 节点增改查删 | [233boy/sing-box](https://github.com/233boy/sing-box/blob/main/README.md) 的 `del` / `ddel` | 增加带引用保护的单节点删除 |
| 可恢复备份 | [3x-ui 备份恢复文档](https://docs.sanaei.dev/docs/operations/backup-restore/) | 增加配置和客户端元数据成套备份、恢复前备份和失败回滚 |
| 批量导出/订阅 | [S-UI](https://github.com/alireza0/s-ui/blob/main/README.md) 的 link/json/clash 订阅 | 增加静态 links/base64/outbound JSON 导出，暂不托管 HTTP 订阅 |
| 调试与状态检查 | [233boy/sing-box](https://github.com/233boy/sing-box/blob/main/README.md) 的 `debug` / `test` | 增加不显示连接凭据的本机诊断 |

暂未纳入：自动 ACME 管理、二维码、多用户流量配额/到期、Web 面板和托管订阅。自动证书管理需要明确现有 acme.sh 的所有权、挑战端口与 DNS 凭据；流量配额需要持久统计和调度，不能仅增加字段。[官方 V2Ray API](https://sing-box.sagernet.org/configuration/experimental/v2ray-api/) 还存在构建能力限制。3x-ui 使用 Xray，仅作管理体验对照，不混用其协议配置。以上功能独立实现，没有复制对照项目代码。

- [sing-box 官方安装与服务管理](https://sing-box.sagernet.org/installation/package-manager/)
- [sing-box 官方配置文档](https://sing-box.sagernet.org/configuration/)
- [SagerNet/sing-box 官方发行版](https://github.com/SagerNet/sing-box/releases)
- [233boy/sing-box](https://github.com/233boy/sing-box)：参考其终端菜单、命令透传和管理思路；本仓库独立实现，没有复制其脚本代码。

本仓库脚本采用 [MIT License](LICENSE)。sing-box 核心独立下载，遵循其自身许可证；本仓库不重新分发核心二进制。

## 出站 IPv6 / IPv4 优先级

v1.21.0 起，主菜单 **19 → 1** 开启 IPv6 优先，**19 → 2** 关闭 IPv6 优先并改为 IPv4 优先，**19 → 3** 查看当前设置。命令行也可使用 `sudo sing-box ip-preference ipv6`、`ipv4` 或 `status`；无参数打开子菜单。

保存会同时设置 `dns.strategy` 和 `route.default_domain_resolver.strategy` 为 `prefer_ipv6` / `prefer_ipv4`。已有默认解析器保留其服务器引用和其他参数；尚未指定时使用 `dns.final`，再回退到第一个 DNS 服务器。尚无 DNS 服务器时添加 `{ "type": "local", "tag": "local" }`，已有服务器和规则保持原样；缺失或重复 tag 导致默认引用不明确时拒绝保存。

这是域名解析的默认优先级，并不强制只使用某个地址族；请求为固定 IP、客户端已解析为 IP，或独立 DNS/路由规则和出站配置显式覆盖策略时，不保证改用 IPv6。服务器仍需具备可用的 IPv6 网络。[官方 DNS 策略](https://sing-box.sagernet.org/configuration/dns/#strategy)及[默认解析器覆盖关系](https://sing-box.sagernet.org/configuration/route/#default_domain_resolver)见文档。

保存前确认、生成成套备份并校验完整配置，保留 JSONC 注释、节点凭据和连接元数据。运行中的服务按需重启，原本停止则继续停止，自启不变；重启失败恢复原配置。重复选择相同设置不写入、不备份、不重启。更新面板不会自动改变当前优先级。


v1.21.1 起，开启 IPv6 优先时，在确认保存后、备份和写入前自动检测公网 IPv6：以 HTTPS 强制 IPv6 直连 `api64.ipify.org`，失败时再尝试 `icanhazip.com`，任一站点返回有效公网 IPv6 才继续保存。检测禁用代理及 curl 默认配置，单站最多 8 秒，总计约 16 秒；不修改系统网络或防火墙。两站均失败、超时、缺少检测依赖或返回非公网 IPv6 时提示并保留原配置、备份集合和服务状态。检测失败仅表示当前无法确认可用，也可能是 DNS 或检测服务故障。改为 IPv4 优先、取消保存、查看状态和重复选择已有策略不触发公网检测。菜单和 `sing-box ip-preference ipv6` 共用这项检查；更新面板不会改变已有 IPv6 优先设置。


## 按入站选择代理出站

v1.22.0 起，主菜单 **20. 出站节点管理** 提供：

- **2 按协议添加**：选择 VLESS、VMess、Hy2、TUIC、AnyTLS、Shadowsocks、Trojan、SOCKS5、HTTP/HTTPS 或直连，设置出站名称及远端已有的地址、端口和认证。VLESS/VMess/Trojan 可按协议选择 TCP、WebSocket、gRPC；VLESS 支持 REALITY/可选 TCP Vision；Hy2 支持 Salamander，TUIC 可选择拥塞控制。
- **3 粘贴分享链接**、**4 从文件导入**、**5 粘贴 outbound JSON**：支持单 outbound 对象、数组、`{"outbounds":[...]}` 和 JSONC 注释；文件还支持每行一个分享链接。粘贴内容不回显；多行 JSON 以单独一行 `END` 结束。只追加出站，重复名称或不兼容字段会拒绝，完整客户端/服务端配置请先提取 outbounds。
- **6 绑定**：按序号选择本面板入站，再选择出站。为此入站增加一条位于原有规则前的 `inbound → outbound` 路由，其他入站继续按原有路由和默认出站转发。此处不修改全局默认出站，也不自动修改 DNS 服务器或独立解析策略。
- **7 取消绑定**：只删除面板记录的绑定规则，保留你原有的规则；规则已被手动修改或重复时拒绝自动处理。取消后按其他规则和默认出站转发，并不强制直连。
- **8 删除出站**：禁止删除仍被绑定、`route.final`、detour、selector 等引用的出站，且保留至少一个出站。删除入站或改名时也需先取消相关绑定。

名称使用 1–64 位字母、数字、短横线或下划线；列表只显示名称、协议、服务器和端口，不展示认证。链接名称无法直接作为合法 tag 时使用稳定的 `import-...` 名称。分享链接只接受明确支持的参数；复杂传输或未支持参数请改用 JSON，避免静默丢失安全设置。不下载订阅 URL，不解析 Clash YAML。

每次保存先确认并校验完整配置，自动成套备份并保留原 JSONC 注释、节点认证、TLS、IPv6 优先与 QUIC BBR 元数据；失败沿用现有事务回滚。运行中的服务会短暂重启，停止状态和开机自启设置保留；重复绑定同一出站不保存或重启。添加成功后还需执行绑定；更新面板不会自动为现有节点切换出站。配置校验不等于远端可达，需使用真实远端凭据并确保对应 TCP/UDP 通畅。

命令行（写操作需交互确认）：

```bash
sudo sing-box outbounds
sudo sing-box outbound-add /root/outbounds.json
sudo sing-box outbound-add /root/node-links.txt
sudo sing-box outbound-bind hysteria2-example proxy-egress
sudo sing-box outbound-bind hysteria2-example -
sudo sing-box outbound-delete proxy-egress
```

### 单个用户绑定出站（v1.26.0）

进入主菜单 **20 → 9**，依次选择入站节点、用户序号和出站；**20 → 10** 选择节点和用户后解除绑定，**20 → 11** 查看用户绑定列表。支持当前多用户模板 VLESS、VMess、Hysteria 2、TUIC、AnyTLS；其他单密码模板仍可使用整入站绑定。

单用户规则同时匹配入站名称和认证用户名，只影响所选用户，优先于整入站默认出站及已有分流规则。重新设置整入站出站时，已有单用户绑定继续优先；未绑定用户和其他节点的同名用户按原规则处理。解除时优先移除面板登记且未被外部修改的规则，恢复其余路由及入站默认出站，不强制改为直连。v1.26.2 起，如果该用户的绑定记录丢失，但配置中仍有唯一一条仅匹配该入站与该用户的简单出站规则，确认后也可解除；保留用户名及其他用户的规则，不猜测原用户名。多人/多入站共用、带其他匹配条件的自定义规则或重复绑定无法安全识别时明确报错，不再误报“未变化”。没有单独绑定时会明确提示仍沿用入站默认及其他路由。

没有名称的用户会自动补充一个唯一的服务端路由标识，UUID/密码保持原样，无需更新客户端认证；解除绑定会还原原名称字段的缺失、null 或空值。重复名称/认证、过期元数据、被外部修改或重复的规则拒绝操作，不接管已有同样的自定义规则。修改已绑定用户的凭据可保留绑定；删除或更名该用户前需先解除绑定。

```bash
sudo sing-box outbound-user-bind my-node 2 proxy-egress # 将第 2 个用户绑定到出站
sudo sing-box outbound-user-bind my-node 2 -            # 解除该用户绑定
```

变更沿用配置和连接信息的成套备份、JSONC 注释保留、核心校验及失败回滚；运行中的服务会短暂重启，停止状态和开机自启保留。同目标绑定和未绑定用户的解除操作不会保存或重启。用户选择期间配置发生变化时会拒绝保存，请重新选择。规则字段依据 [sing-box auth_user 文档](https://sing-box.sagernet.org/configuration/route/rule/#auth_user)。


## Snell 入站

v1.23.0 起，主菜单 **8 → 19** 添加 Snell v5（客户端配置使用 v4），**8 → 20** 添加 Snell v6。使用 sing-box 1.14+ 原生 Snell，无需另外安装 snell-server；不支持的旧核心会在保存校验时拒绝，不自动替换核心。支持自定义名称、TCP 端口、隐藏输入 PSK（回车自动生成）、v5 none/HTTP 混淆及 v6 default/unshaped/unsafe-raw 模式（unsafe-raw 不提供加密，仅用于调试或已有安全隧道内）。v6 PSK 为 12–255 UTF-8 字节；模板 PSK 上限统一为 255 字节。Snell 监听 TCP，可与 Hy2/TUIC 的同号 UDP 端口共用。UDP 转发封装在 Snell TCP 连接中。

支持主菜单 11 修改 PSK（回车保留、`@new` 重新生成）和协议相关设置，保留注释、其他节点和出站绑定；按原服务状态启动/重启并在失败时回滚。添加仍会自动启动尚未运行的服务；修改不自动启动停止的服务。当前向导为单 PSK 模板，多用户 Snell JSON 不会被静默转换或丢弃用户，请使用完整 JSON 管理。

查看配置时可导出 sing-box outbound JSON 及 **Surge `[Proxy]` 配置行**。Snell 没有通用标准分享 URI，不伪造 `snell://` 链接。v5 服务端使用客户端 `version=4`，不启用 Surge v5 QUIC Proxy Mode；v6 客户端使用 `version=6` 并与服务端模式一致。Surge 兼容性及客户端版本请参考[官方 Snell 文档](https://manual.nssurge.com/policies/snell.html)和[sing-box Snell 入站说明](https://sing-box.sagernet.org/configuration/inbound/snell/)。含逗号/空格等复杂字符的 PSK 保留在 JSON 中，但拒绝生成可能歧义的 Surge 行，建议使用自动生成的 PSK。

批量 `export json` 包含 Snell；`export links/base64` 遇到 Snell 会拒绝混入 Surge 行并提示改用 JSON，避免输出不能按 URI 导入的混合文件。更新面板本身不会添加真实 Snell 节点或重启现有节点。


## Snell + ShadowTLS v3

v1.24.0 起，主菜单 **8 → 21** 添加 Snell v5（客户端 v4）与 ShadowTLS v3 组合。输入组合名称、公网 TCP 端口、Snell PSK、ShadowTLS 密码、TLS 1.3 握手站点/端口、匹配证书的 SNI 及本机公网连接地址。两层密码可分别自动生成；无需本地证书，也无需安装额外服务。公网只开放 ShadowTLS 端口，内部 Snell 固定绑定 `127.0.0.1:0`（由系统分配随机本机端口），由 ShadowTLS 的 `detour` 注入 Snell。

列表中组合显示为一个逻辑节点及其公网端口，自动隐藏受管外层组件。修改配置会同时更新两层；当前组合名称固定，如需改名请新建后迁移。删除时成对移除，若被路由引用则先取消绑定；不允许单独修改/删除外层组件。面板只处理与元数据完整匹配的受管组合，缺失或被手动改过的组件会拒绝自动修改，避免误删。全部写入复用成套备份、JSONC 保留及事务回滚；原本停止的服务只在新增时自动启动。

客户端需支持 **ShadowTLS v3 + Snell v4**。查看配置可导出包含两个 outbound、`detour` 和默认 route 的配置片段，必须完整保留依赖；批量 JSON 导出也会同时包含两层。另提供官方 Surge `[Proxy]` 配置行，含 `shadow-tls-password`、`shadow-tls-version=3`、`shadow-tls-sni`。不会生成通用 URI 或绕过证书验证；复杂密码不能安全写为 Surge 行时，请使用完整 JSON。详见[Surge 官方 Shadow TLS 说明](https://manual.nssurge.com/policies/tls.html)。

握手站点必须可从服务器访问、支持 TLS 1.3 且兼容 ShadowTLS v3，证书须匹配 SNI；仅确认 TLS 1.3 能力不等于链路已可用，仍需客户端实际连接验证。这里的真实 TLS 握手与 Snell 内置 TLS 混淆不同；客户端默认校验证书，不使用 `insecure`。服务器全局 IPv6 优先、其他路由和节点凭据不因面板更新而改变。


## 独立 Xray 面板

同仓库另提供完全独立的 [`xray-manager.sh`](xray-manager.sh)，入口命令为 `xray`，使用自己的 `xray.service`、配置、核心和备份目录；本 sing-box 脚本保持原有行为。安装和功能说明见 [README_XRAY.md](README_XRAY.md)。

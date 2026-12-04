# Windows CMD 与常用系统命令手册

> [!note] 环境
> Windows Terminal 是终端宿主，CMD（cmd.exe）是 Shell，PowerShell 是另一种 Shell。本文命令默认在 CMD 中运行；批处理代码另作标注。输入 `help` 或 `命令 /?` 可查参数。`>`、`|` 等符号在真实命令中不需要 Markdown 转义符。

## 0. 路径、权限与命令执行

`C:\Users\Name` 是绝对路径，`.` 是当前目录，`..` 是父目录，`%USERPROFILE%` 是当前用户目录。路径含空格用双引号；CMD 的环境变量形式为 `%变量名%`，不是 zsh 的 `$变量名`。

```bat
cd /d "%USERPROFILE%\Documents"
dir /a
mkdir "Command Practice"
cd "Command Practice"
echo Hello>hello.txt
type hello.txt
```

`cd D:\Work` 仅更改 D 盘记录的目录，当前盘符可能仍为 C；直接 `cd /d D:\Work` 才同时切换。可拖动文件到终端取得路径。使用普通权限做日常操作，需要管理权限时再单独启动管理员 CMD。

> [!warning] 删除与覆盖
> `del`、`rd /s` 不经过回收站；`>` 覆盖目标内容；`/MIR` 会删除目标多余内容。先列出文件、确认绝对路径并备份。不要在系统目录练习删除或权限修改。

## 一、文件与目录管理

这些是最基础的命令，用于浏览、创建、删除文件和文件夹。

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`dir`** | 显示当前目录下的文件和子文件夹列表 | `dir`<br>`dir /w`（宽格式显示）<br>`dir /p`（分页显示） | 相当于 Linux 的 `ls` |
| **`cd`** | 切换目录 | `cd ..`；`cd /d D:\Work`；`cd "C:\Program Files"` | `/d` 同时切换盘符；单独 `cd` 查看当前目录 |
| **`mkdir`** 或 **`md`** | 创建新文件夹 | `mkdir MyFolder`<br>`md "My Folder"`（路径含空格要加引号） | 可一次创建多级目录 |
| **`rmdir`** 或 **`rd`** | 删除空文件夹 | `rmdir MyFolder`<br>`rmdir /s MyFolder`（删除文件夹及其所有内容） | `/s` 删除目录树，`/q` 安静模式 |
| **`del`** 或 **`erase`** | 删除文件 | `del file.txt`<br>`del *.tmp`（删除所有tmp文件）<br>`del /p *.*`（逐个确认删除） | 删除后不进回收站，谨慎使用 |
| **`copy`** | 复制文件 | `copy source.txt dest.txt`<br>`copy *.txt D:\backup\` | 可合并文件：`copy a.txt+b.txt c.txt` |
| **`xcopy`** | 高级复制文件和目录树 | `xcopy C:\src D:\dst /E /I` | `/E` 复制目录含空目录，`/H` 复制隐藏文件 |
| **`robocopy`** | 可靠复制目录树 | `robocopy "C:\src" "D:\dst" /E /R:2 /W:3` | `/E` 包含空目录；`/MIR` 会删除目标多余文件，先 `/L` 预览 |
| **`move`** | 移动文件或目录 | `move file.txt D:\folder\`<br>`move old.txt new.txt`（重命名） | 也可用于重命名文件和文件夹 |
| **`rename`** 或 **`ren`** | 重命名文件或文件夹 | `ren oldname.txt newname.txt`<br>`ren *.jpg *.jpeg` | 不支持跨盘符重命名 |
| **`type`** | 在命令行中显示文本文件内容 | `type readme.txt` | 类似 Linux 的 `cat` |
| **`more`** | 分屏显示文本文件内容 | `type long.txt \| more`<br>`more long.txt` | 按空格翻页，按 Q 退出 |
| **`find`** | 在文件中搜索字符串 | `find "error" log.txt`<br>`find /i "hello" *.txt`（不区分大小写） | `/n` 显示行号 |
| **`findstr`** | 增强版字符串搜索（支持正则） | `findstr "error" *.log`<br>`findstr /r "[0-9]" file.txt` | 比 `find` 更强大 |

---

## 二、系统信息与管理

用于查询系统状态、关机、查看进程等。

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`systeminfo`** | 显示详细的系统配置信息 | `systeminfo` | 包括 OS 版本、内存、网卡、补丁等 |
| **`tasklist`** | 列出当前正在运行的进程 | `tasklist`<br>`tasklist /fi "imagename eq chrome.exe"` | 类似 Linux 的 `ps` |
| **`taskkill`** | 终止一个或多个进程 | `taskkill /pid 1234`<br>`taskkill /im notepad.exe /f` | `/f` 强制终止 |
| **`shutdown`** | 关机、重启、注销 | `shutdown /s /t 60`（60秒后关机）<br>`shutdown /r /t 0`（立即重启）<br>`shutdown /a`（取消关机） | `/s`关机，`/r`重启，`/l`注销 |
| **`ver`** | 显示当前 Windows 版本号 | `ver` | 快速查看系统版本 |
| **`whoami`** | 显示当前登录的用户名 | `whoami` | 快速确认身份 |
| **`hostname`** | 显示计算机名称 | `hostname` | 可用于远程识别 |
| **`set`** | 显示、设置或删除环境变量 | `set`（显示所有）<br>`set PATH`（显示特定变量） | 修改仅影响当前进程及之后启动的子进程 |
| **`path`** | 显示或设置可执行文件的搜索路径 | `path`<br>`path C:\mybin;%PATH%` | 影响命令查找范围 |
| **`date`** 和 **`time`** | 显示或更改系统日期/时间 | `date /t`<br>`time /t` | 可加参数自动设置 |
| **`cls`** | 清空屏幕 | `cls` | 类似 Linux 的 `clear` |
| **`exit`** | 退出 CMD 窗口 | `exit` | 关闭当前命令行会话 |

---

## 三、网络相关命令

网络故障排查和配置的必备命令。

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`ipconfig`** | 显示网络配置信息 | `ipconfig`（基本）<br>`ipconfig /all`（详细信息）<br>`ipconfig /release`（释放IP）<br>`ipconfig /renew`（重新获取IP）<br>`ipconfig /flushdns`（刷新DNS缓存） | 最常用的网络命令之一 |
| **`ping`** | 测试网络连通性和延迟 | `ping google.com`<br>`ping -n 10 192.168.1.1`（发送10个包）<br>`ping -t 8.8.8.8`（持续ping，Ctrl+C停止） | `/t` 持续 ping |
| **`tracert`** | 追踪数据包到达目标经过的路由 | `tracert google.com`<br>`tracert -d 8.8.8.8`（不解析主机名，更快） | 定位网络瓶颈 |
| **`pathping`** | 结合 ping 和 tracert，分析网络质量 | `pathping google.com` | 显示丢包率和延迟统计 |
| **`nslookup`** | 查询 DNS 解析记录 | `nslookup google.com`<br>`nslookup 8.8.8.8`（查询 PTR 记录，如存在） | 可用于排查域名解析问题 |
| **`netstat`** | 显示网络连接、路由表、端口监听 | `netstat -an`（所有连接和端口）<br>`netstat -b`（显示进程名，需管理员）<br>`netstat -r`（显示路由表） | `-o` 显示进程 PID |
| **`route`** | 查看或管理 IP 路由 | `route print` | 添加/删除路由会改变网络；不直接照抄未知网关 |
| **`arp`** | 显示或修改 ARP 缓存（IP→MAC） | `arp -a`（显示缓存）<br>`arp -d`（清空缓存） | 用于局域网问题排查 |
| **`netsh`** | 网络配置和排障的强大工具 | `netsh interface show interface`<br>`netsh winsock reset`（重置网络栈） | 子命令极多，可修改防火墙、WiFi 等 |
| **`telnet`** | 测试端口连通性 | `telnet 192.168.1.1 80` | 需先在“启用或关闭Windows功能”中开启 |
| **`curl`** | 命令行 HTTP 请求工具 | `curl https://api.example.com`<br>`curl -O https://example.com/file.zip`（下载文件） | Win10 1803 后内置 |
| **`ssh`** | SSH 远程连接 | `ssh user@192.168.1.100` | Windows 10/11 可选功能；用 where ssh 检查 |

---

## 四、磁盘与文件系统

管理磁盘分区、格式化、修复等。

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`diskpart`** | 磁盘分区管理工具（交互式） | `diskpart` → `list disk` → `select disk 0` → `list partition` | 功能强大，操作需谨慎 |
| **`chkdsk`** | 检查磁盘错误并修复 | `chkdsk C:`（只读检查）<br>`chkdsk D: /f /r`（修复错误+恢复坏扇区） | `/f` 修复，`/r` 查找坏扇区并尝试恢复可读信息（包含 /f） |
| **`format`** | 格式化卷 | `format /?` 查看参数 | 高危：确认盘符、备份、文件系统；不作为普通清理命令 |
| **`vol`** | 显示磁盘卷标和序列号 | `vol C:` | 快速查看卷信息 |
| **`label`** | 创建、修改或删除磁盘卷标 | `label D: MyDrive` | 也可直接 `label` 按提示操作 |
| **`fsutil`** | 高级文件系统操作 | `fsutil volume queryfree C:`（查询空闲空间）<br>`fsutil fsinfo drives`（列出所有驱动器） | 管理员权限常用 |
| **`compact`** | 显示或更改 NTFS 压缩状态 | `compact /c /s C:\data`（压缩目录） | 节省空间但可能影响性能 |
| **`mountvol`** | 创建、列出或删除卷装载点 | `mountvol` | 用于管理盘符与卷的挂载 |

---

## 五、用户与权限管理

管理用户账户、组成员、文件权限等。

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`net user`** | 查看和管理本地账户 | `net user`；`net user DemoUser`；`net user DemoUser * /add` | 创建/修改需管理员；用 `*` 交互输入密码，不把密码写入命令 |
| **`net localgroup`** | 管理本地组 | `net localgroup administrators`<br>`net localgroup users newuser /add` | 将用户加入组 |
| **`runas`** | 以其他用户权限运行程序 | `runas /user:admin "cmd.exe"`<br>`runas /profile /env /user:domain\name "notepad.exe"` | 无需切换登录 |
| **`whoami`** | 显示当前用户及权限 | `whoami /all` | 查看详细令牌信息 |
| **`icacls`** | 查询或修改 ACL | `icacls "C:\folder"` | 修改 ACL 前记录原权限；禁止盲目授予 Everyone 完全控制 |
| **`cacls`** | 旧版文件权限管理命令 | `cacls C:\folder /E /P user:R` | 已淘汰，建议用 `icacls` |
| **`takeown`** | 取得文件所有权 | `takeown /?` | 所有权不等于所有访问权限，不应随意递归接管系统目录 |

---

## 六、进程与服务管理

| 命令 | 功能说明 | 使用示例 | 备注 |
| :--- | :--- | :--- | :--- |
| **`sc`** | 与服务控制管理器通信（创建、查询、停止服务等） | `sc query`（列出服务状态）<br>`sc stop Spooler`（停止打印服务）<br>`sc start WSearch`（启动搜索服务） | 功能极强，需管理员 |
| **`wmic`** | 旧版 WMI 命令行（已弃用） | `wmic process list brief`（仅旧系统） | 新版 Windows 可能没有；推荐 PowerShell `Get-CimInstance Win32_Process` |
| **`schtasks`** | 计划任务管理 | `schtasks /query`（列出任务）<br>`schtasks /create /tn "MyTask" /tr "C:\script.bat" /sc daily` | 自动化脚本必备 |

---

## 七、批处理与流程控制

用于编写 `.bat` 脚本时的常见命令。

| 命令 | 功能说明 | 示例/说明 |
| :--- | :--- | :--- |
| **`echo`** | 显示消息或开启/关闭回显 | `echo Hello`<br>`echo off` / `echo on` |
| **`@`** | 隐藏当前行的回显 | `@echo off` |
| **`rem`** | 注释 | `rem 这是一行注释` |
| **`pause`** | 暂停脚本执行，按任意键继续 | `pause` |
| **`if`** | 条件判断 | `if exist file.txt (echo 存在) else (echo 不存在)` |
| **`for`** | 循环命令 | `for %i in (*.txt) do echo %i`（交互 CMD） |
| **`setlocal`** / **`endlocal`** | 限制变量的作用范围 | 常用于防止变量污染 |
| **`call`** | 从一个批处理调用另一个 | `call other.bat` |
| **`goto`** | 跳转到标签 | `goto :label` |
| **`title`** | 修改 CMD 窗口标题 | `title 我的脚本` |
| **`color`** | 更改控制台前景/背景色 | `color 0A`（黑底绿字） |
| **`timeout`** | 延迟指定秒数 | `timeout /t 5 /nobreak` |

---

## 八、实用小技巧与杂项

| 命令 | 功能说明 | 示例 |
| :--- | :--- | :--- |
| **`\|`**（管道） | 把输出作为后一个命令的输入 | `dir \| find ".txt"` |
| **`>`** | 将输出重定向到文件（覆盖） | `dir > list.txt` |
| **`>>`** | 将输出追加到文件末尾 | `echo Done >> log.txt` |
| **`<`** | 从文件读取输入 | `sort < input.txt` |
| **`&`** | 依次执行多个命令 | `cd C:\ & dir` |
| **`&&`** | 只有前一个命令成功时才执行下一个 | `ping google.com && echo 在线` |
| **`\|\|`** | 前一命令失败时才执行后一命令 | `copy a.txt b.txt \|\| echo 复制失败` |
| **`cd`** 或 **`chdir`** | 查看当前完整路径 | `cd` 不带参数 |
| **`start`** | 在新窗口中运行程序或打开文件/网址 | `start notepad.exe`<br>`start https://google.com` |
| **`where`** | 查找命令或文件的位置 | `where ping`<br>`where *.exe` |

---

## 九、系统维修、图形工具与安装

| 命令 | 用途 | 注意 |
|---|---|---|
| `sfc /scannow` | 检查受保护系统文件 | 管理员 CMD；不等同于磁盘修复 |
| `DISM /Online /Cleanup-Image /ScanHealth` | 检查组件存储损坏 | 管理员；可能耗时 |
| `DISM /Online /Cleanup-Image /RestoreHealth` | 修复组件存储 | 管理员；通常需可用修复来源 |
| `gpupdate /force` | 重新应用组策略 | 某些策略仍需注销/重启 |
| `dxdiag` | DirectX 与显示设备信息 | 图形工具 |
| `msinfo32` | 系统信息 | 图形工具 |
| `eventvwr.msc` | 事件查看器 | 按时间、来源排查事件 |
| `devmgmt.msc` | 设备管理器 | 查看驱动、设备错误 |
| `diskmgmt.msc` | 磁盘管理 | 先确认磁盘编号 |
| `compmgmt.msc` / `services.msc` | 计算机管理/服务 | 不随意停用系统服务 |
| `regedit` / `msconfig` | 注册表/系统配置 | 修改前备份；不懂则仅查看 |
| `calc` / `notepad` / `mstsc` | 计算器/记事本/远程桌面 | 远程访问需授权 |
| `cleanmgr` / `taskmgr` | 磁盘清理/任务管理器 | 也可使用设置中的存储管理 |
| `start "" ms-settings:` | 打开 Windows 设置 | 首个引号参数是窗口标题 |
| `winget search` / `winget list` | 搜索/列出软件包 | 需 Windows Package Manager 可用 |
| `winget upgrade` | 查看可升级软件 | 确认软件 ID 和来源后再升级 |

系统文件异常时，常见流程是先检查系统组件存储、需要时执行 DISM 修复，再 `sfc /scannow`。如果存在硬盘 I/O 错误，优先备份数据，而不是反复运行修复。

## 十、实战：安全备份、端口与网络排查

### 10.1 Robocopy 目录备份

```bat
robocopy "C:\Projects" "D:\Backup\Projects" /E /R:2 /W:3 /L
```

`/L` 只列计划，不复制、不删除。查看计划无误后去掉 `/L`。大目录可加 `/MT:8`，记录日志可用 `/LOG:"D:\backup.log"`。`/MIR` 等价于镜像目的目录（包括清除额外项），并非一般增量备份的默认选项。Robocopy 退出码 0–7 通常不是致命复制失败，8 及以上表示至少一项失败，不宜直接用 `&&` 判断所有情况。

### 10.2 查看端口占用

```bat
netstat -ano | findstr ":8080"
tasklist /fi "PID eq 1234"
```

先检查是否为 `LISTENING` 及正确的本地端口，确认 PID 后再决定是否正常关闭应用。仅匹配字符串可能包含远端端口或 80801 等，不能不看输出就结束进程。

### 10.3 网络问题的排查顺序

```bat
ipconfig /all
ping 127.0.0.1
nslookup example.com
tracert example.com
curl.exe -I https://example.com
```

依次查看本机网卡与网关、名称解析、路径、HTTP 响应。网关地址必须以本机 `ipconfig` 输出为准。Ping 失败可能仅因 ICMP 被过滤；DNS 有结果也不代表 HTTPS 可访问。`ipconfig /flushdns` 仅清本地解析缓存，不会修复所有网络问题；`netsh winsock reset` 涉及系统配置，最后才考虑。

## 十一、批处理脚本：变量、错误码和路径

### 11.1 交互模式与 .bat 文件

交互 CMD 中循环写 `for %i in (*.txt) do echo %i`；保存为 `.bat` 后必须写 `%%i`。`%~dp0` 是当前脚本所在目录（带末尾反斜杠）；`%~1` 是去掉外层引号的第一个参数。建议 `set "NAME=value"`，避免意外尾部空格。

```bat
@echo off
setlocal
pushd "%~dp0" || exit /b 1
if not exist "output" mkdir "output"
for %%F in (*.txt) do (
    echo %%~nxF
)
popd
endlocal
exit /b 0
```

`pushd` 记录目录，`popd` 返回。`setlocal` 让变量修改不污染调用者。批处理中 `exit /b` 只结束当前批处理/子程序。

### 11.2 重定向与错误处理

```bat
some-command > "run.log" 2>&1
if errorlevel 1 echo Command failed
```

`2>&1` 将标准错误合并到标准输出，必须注意顺序；`if errorlevel 1` 判断退出码大于等于 1。括号块内 `%变量%` 可能在整块解析时就展开；确有需要时使用 `setlocal EnableDelayedExpansion` 与 `!变量!`，但包含感叹号的数据须谨慎处理。

## 十二、PowerShell 衔接（补充）

PowerShell 命令输出是对象，而 CMD 多是文本。不要把 CMD 的 `set`、`%PATH%` 与 PowerShell 的 `$env:PATH` 混用。在 PowerShell 中可用 `Get-Command`、`Get-Process`、`Get-Service`、`Get-ChildItem`、`Test-NetConnection -ComputerName example.com -Port 443`。需要运行原生命令 `curl` 时显式输入 `curl.exe`，避免旧版别名差异。

## 十三、快捷键

| 键 | 作用 |
|---|---|
| Tab / Shift+Tab | 循环补全路径（依配置） |
| ↑ / ↓ | 浏览命令历史 |
| F7 | 经典控制台显示历史（宿主支持时） |
| Ctrl+C | 中断前台命令；有选区时终端可能优先复制 |
| Ctrl+Shift+C/V | Windows Terminal 常见复制粘贴绑定，可自定义 |
| `doskey /history` | 查看本会话的历史 |
| `cls` | 清理屏幕显示 |

## 十四、Windows 系统常用快捷键（补充）

| 快捷键 | 功能 |
|---|---|
| `Win + E` | 文件资源管理器 |
| `Win + R` | 打开运行对话框 |
| `Win + I` | 设置 |
| `Win + L` | 锁屏 |
| `Win + D` | 显示/恢复桌面 |
| `Win + V` | 剪贴板历史（需启用） |
| `Win + Shift + S` | 截图工具的区域截取 |
| `Win + Tab` | 任务视图 |
| `Win + Ctrl + D` | 新建虚拟桌面 |
| `Win + Ctrl + ←/→` | 切换虚拟桌面 |
| `Win + ←/→` | 窗口贴靠 |
| `Win + Z` | Windows 11 贴靠布局（支持时） |
| `Ctrl + Shift + Esc` | 任务管理器 |
| `Alt + Tab` | 在活动窗口间切换 |
| `Alt + F4` | 关闭活动窗口 |
| `F2` | 资源管理器中重命名选中项 |
| `Ctrl + Shift + N` | 资源管理器中新建文件夹 |
| `Ctrl + L` | 资源管理器或浏览器地址栏 |

快捷键会受键盘布局、当前焦点以及远程桌面设置影响。Windows Terminal 可在设置的 Actions 中检查自己的终端快捷键绑定。

## 官方参考与版本核验

- https://learn.microsoft.com/windows-server/administration/windows-commands/windows-commands
- https://learn.microsoft.com/zh-cn/windows-server/administration/windows-commands/robocopy
- https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/setlocal

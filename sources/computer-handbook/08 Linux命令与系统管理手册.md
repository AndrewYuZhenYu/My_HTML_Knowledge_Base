# Linux 命令与系统管理手册

> [!abstract] 使用范围
> 以 Ubuntu 24.04 LTS、Debian 及 Bash 为主要环境，兼顾 Fedora/RHEL、Arch Linux、WSL 和常见虚拟机。包含日常命令、Shell、软件安装、文件权限、系统服务、磁盘、网络、远程连接、开发调试、自动化及故障诊断。此手册不是要求逐条执行的安装脚本；应根据实际任务选择命令。

## 章节索引

- [[#0. 入门与使用规则]]
- [[#1. 文件系统与路径]]
- [[#2. 文件内容、文本编辑与数据处理]]
- [[#3. Shell：命令组合、变量与终端操作]]
- [[#4. 软件包管理与安装]]
- [[#5. 用户、用户组与权限]]
- [[#6. 进程、任务与系统资源]]
- [[#7. 系统信息、硬件、日期和启动]]
- [[#8. systemd 服务、启动与日志]]
- [[#9. 磁盘、分区、文件系统与挂载]]
- [[#10. 压缩、归档、备份和同步]]
- [[#11. 网络接口、IP、路由与 DNS]]
- [[#12. HTTP、下载、远程连接和文件传输]]
- [[#13. 防火墙与基础系统安全]]
- [[#14. Bash 脚本与自动化]]
- [[#15. 定时任务与计划执行]]
- [[#16. 软件开发：C/C++、Python、Node.js 与 Git]]
- [[#17. 虚拟机、Ubuntu 桌面与 WSL]]
- [[#18. 容器与基础部署]]
- [[#19. 常见故障：按现象选择命令]]
- [[#20. 综合速查与常用工具安装索引]]

---

## 0. 入门与使用规则

### 0.1 Linux、发行版、终端与 Shell

Linux 严格来说是内核，负责进程调度、内存、设备与文件系统等。Ubuntu、Debian、Fedora、Arch 是发行版，将内核、用户空间工具、软件包管理器等组织成可用系统。

终端（Terminal）是输入和显示文字的界面；Shell 是解释这些文字并执行程序的命令解释器。Ubuntu 常用 Bash，其他系统也可能使用 zsh、fish 或 dash。GNOME Terminal、VS Code 的集成终端与 SSH 登录后的终端均可运行 Shell。

```bash
cat /etc/os-release       # 查看发行版信息
uname -r                  # 查看内核版本
uname -m                  # 查看当前机器架构
printf '%s\n' "$SHELL"     # 查看账户配置的登录 Shell（不一定是当前 Shell）
ps -p $$ -o comm=         # 查看当前 Shell 进程的名称
```

常见架构：`x86_64`（AMD/Intel 64 位）、`aarch64`（ARM64）。软件包名称中也可能使用 `amd64`、`arm64`。

### 0.2 如何读懂命令

通常格式为 `命令 [选项] [参数]`。方括号表示可选内容，不应照抄。例：`ls -lh /etc` 中 `ls` 是命令，`-l` 与 `-h` 是选项，`/etc` 是目标目录。长选项通常以 `--` 开头，如 `ls --all`。不同命令的选项不能靠字母猜测；`-r` 在不同工具中可能表示递归、逆序或其他含义。

| 写法 | 意义 |
|---|---|
| `command --help` | 查看程序的帮助（并非所有程序支持） |
| `man ls` | 阅读 ls 的完整手册 |
| `man 5 passwd` | 阅读第 5 节 passwd 文件格式，而非第 1 节命令 |
| `man -k network` | 搜索手册关键字（索引须存在） |
| `info coreutils` | GNU 工具的扩展文档（需安装 info 与文档） |
| `help cd` | Bash 内置命令帮助 |
| `type -a python3` | 查找命令的类型和位置 |
| `command -v gcc` | 判断 Shell 能否找到 gcc |
| `apropos ssh` | 按主题查找手册 |

`man` 和 `less` 内常用按键：`q` 退出，`Space` 下一页，`b` 上一页，`/关键词` 搜索，`n` 下一个，`N` 上一个，`g` 开头，`G` 末尾。

### 0.3 权限和安全红线

普通命令通常不需要 `sudo`。`sudo` 以授权身份执行单条命令，默认常是 root；不应在不了解命令作用时一律加 sudo。

> [!danger] 可能造成数据丢失或服务中断的操作
> `rm -rf`、`mkfs`、`dd` 写入设备、`wipefs`、分区编辑、`rsync --delete`、`chmod -R`、`chown -R`、防火墙和远程网络配置，以及 `git reset --hard` 等，都应先确认目标、备份和恢复路径。没有必要时不要执行。不要直接运行陌生网站提供的 `curl ... | bash`，也不要给整个系统目录赋予 777 权限。

以下例子中 `user`、`server.example.com`、`/path/to/...`、`/dev/sdX` 等是示例，需替换为实际值。代码块不带 `$`、`#` 提示符，`#` 后为注释。示例中的域名、文件名、服务名不代表真实存在。

### 0.4 创建安全练习目录

```bash
mkdir -p "$HOME/linux-practice"
cd "$HOME/linux-practice" || exit
printf 'hello\nworld\n' > hello.txt
pwd
ls -l
```

所有普通文件操作均可先在这个目录试验。在交互终端中，`exit` 会关闭当前 Shell；如果不希望退出，可改用 `cd ... && pwd`。

---

## 1. 文件系统与路径

### 1.1 路径基础

| 符号 | 含义 | 示例 |
|---|---|---|
| `/` | 文件系统根目录 | `/etc/hosts` |
| `~` | 当前用户主目录 | `cd ~` |
| `.` | 当前目录 | `ls .` |
| `..` | 父目录 | `cd ..` |
| `-` | 在 cd 中表示前一个目录 | `cd -` |
| 绝对路径 | 从 `/` 开始 | `/home/alice/project` |
| 相对路径 | 从当前目录解析 | `src/main.cpp` |

Linux 路径通常区分大小写。`Main.cpp` 与 `main.cpp` 可能是两个文件。路径含空格应整体引用，例如 `cd "$HOME/My Projects"`；不要写 `cd "~/My Projects"`，双引号内的 `~` 不会展开。

### 1.2 Linux 目录结构

| 目录 | 主要用途 |
|---|---|
| `/home` | 普通用户主目录 |
| `/root` | root 的主目录，不是根目录 `/` |
| `/etc` | 系统和服务配置 |
| `/usr/bin` | 大量普通用户程序 |
| `/usr/sbin` | 大量系统管理程序 |
| `/bin`、`/sbin` | 传统基础程序位置；现代系统可能链接到 `/usr` |
| `/lib`、`/usr/lib` | 共享库等 |
| `/var/log` | 日志文件（也可能由 journal 管理） |
| `/var/lib` | 服务持久化状态 |
| `/var/cache` | 软件缓存 |
| `/tmp` | 临时文件，可能被自动清理 |
| `/run` | 本次启动期间的运行状态 |
| `/dev` | 设备节点，如磁盘和终端 |
| `/proc` | 内核和进程信息的虚拟文件系统 |
| `/sys` | 设备、驱动、内核对象的虚拟文件系统 |
| `/mnt`、`/media` | 常见挂载点 |
| `/opt` | 部分第三方软件 |
| `/usr/local` | 本机管理员独立安装的软件 |

不要因为某个文件位于 `/proc` 或 `/sys` 就把它当普通文件随意编辑；其中部分写操作会修改内核状态。

### 1.3 导航与目录浏览

| 命令 | 功能 | 示例与说明 |
|---|---|---|
| `pwd` | 显示工作目录 | `pwd -P` 显示解析符号链接后的实际路径 |
| `cd` | 切换目录 | `cd /etc`、`cd ..`、`cd -` |
| `ls` | 查看目录 | `ls -lah` 详细显示，包括隐藏文件 |
| `ls -lt` | 按修改时间排序 | 最近修改排在前面 |
| `ls -lS` | 按大小排序 | 大文件在前 |
| `ls -ld` | 查看目录本身 | `ls -ld /tmp`，不列出里面的内容 |
| `tree` | 树状目录 | `tree -L 2 -a`，需安装 |
| `realpath` | 解析路径 | `realpath ./src/main.cpp` |
| `dirname` | 取路径目录部分 | `dirname /etc/hosts` |
| `basename` | 取文件名 | `basename /etc/hosts` |
| `pushd`、`popd` | 使用目录栈 | `pushd /etc` 后 `popd` 返回 |
| `dirs -v` | 查看目录栈 | Bash 内置 |

`ls -l` 中常见输出字段：文件类型与权限、硬链接数量、所有者、所属组、大小、修改时间、文件名。

> [!tip] 脚本中的文件名
> 不建议用 `for f in $(ls)` 遍历文件。文件名可能包含空格、换行或通配符。使用 Shell glob（如 `for f in ./*.txt`）、数组，或 `find -print0` 配合支持 NUL 分隔的工具。

### 1.4 创建、复制、移动、删除

| 命令 | 功能 | 示例 |
|---|---|---|
| `mkdir` | 创建目录 | `mkdir notes` |
| `mkdir -p` | 递归创建父目录 | `mkdir -p project/src/include` |
| `rmdir` | 删除空目录 | `rmdir empty` |
| `touch` | 创建空文件或更新时间戳 | `touch main.cpp` |
| `cp` | 复制文件 | `cp a.txt b.txt` |
| `cp -r` | 递归复制目录 | `cp -r src backup` |
| `cp -a` | 归档式复制 | `cp -a src/. backup/`（保留尽可能多的属性，复制目录内容） |
| `cp -i` | 覆盖前询问 | `cp -i a.txt b.txt` |
| `mv` | 移动、重命名 | `mv old.txt new.txt` |
| `mv -i` | 覆盖前询问 | `mv -i a.txt dest/` |
| `rm -i` | 逐项确认删除 | `rm -i draft.txt` |
| `rm -r` | 递归删除目录 | 仅确认目录内容后执行 |
| `install -D` | 复制并设置权限，创建父目录 | `install -D -m 644 config.ini "$HOME/.config/demo/config.ini"` |
| `mktemp` | 创建唯一临时文件或目录 | `mktemp -d` |
| `truncate` | 修改文件逻辑长度 | `truncate -s 1M test.bin`（会截断原有内容） |

`cp -a src backup` 的结果与 `backup` 是否存在有关；若希望明确复制 `src` 的内容到已存在的 `backup`，使用 `cp -a src/. backup/`。

`rm` 默认直接解除文件名与文件数据的关联，不会移动到桌面回收站。桌面环境可使用 `gio trash file.txt`（视工具和文件系统而定）。

```bash
mkdir -p src backup
printf 'version 1\n' > src/config.txt
cp -a src/. backup/
ls -l backup
mv backup/config.txt backup/config.old.txt
rm -i backup/config.old.txt
```

### 1.5 文件属性与链接

| 命令 | 作用 | 示例 |
|---|---|---|
| `file` | 判断文件类型 | `file main.cpp` |
| `stat` | 显示详细元数据 | `stat hello.txt` |
| `stat -c` | 自定义 GNU stat 输出 | `stat -c '%n %s %y' hello.txt` |
| `ls -i` | 显示 inode 编号 | `ls -i hello.txt` |
| `readlink` | 查看符号链接目标 | `readlink link.txt` |
| `readlink -f` | 解析规范路径 | `readlink -f link.txt` |
| `ln` | 建立硬链接 | `ln hello.txt hard.txt` |
| `ln -s` | 建立符号链接 | `ln -s hello.txt soft.txt` |
| `unlink` | 删除一个文件名或链接 | `unlink soft.txt` |

硬链接指向同一 inode。修改任一硬链接所访问的文件数据，其他硬链接可见同一变化；删除其中一个名字不会删除其他名字。硬链接通常不能跨文件系统，也通常不能为普通目录创建。

符号链接保存目标路径。目标被移动、删除时，符号链接可能失效；符号链接可跨文件系统并指向目录。相对目标路径以链接所在目录为基准，而不是调用者当前目录。

```bash
printf 'demo\n' > original.txt
ln original.txt hard.txt
ln -s original.txt soft.txt
ls -li original.txt hard.txt soft.txt
```

### 1.6 查找文件：find、locate、fd

`find` 实时遍历目录，支持名称、类型、大小、时间、权限等条件；`locate` 查询索引，速度快但可能不包含刚创建的文件。

```bash
find . -type f -name '*.cpp'       # 文件名匹配，区分大小写
find . -type f -iname '*.jpg'      # 不区分大小写
find . -maxdepth 2 -type d        # 只搜索一定深度
find . -type f -size +100M        # 大于 100 MiB（find 的 M 为 MiB）
find . -type f -mtime -7          # 修改时间距今不足 7 个整天
find . -type f -mmin -30          # 最近 30 分钟内修改
find . -type f -empty             # 空文件
find . -type l                    # 符号链接
find . -type f -name '*.log' -print
```

组合条件中 `-a` 为与（默认），`-o` 为或，`!` 为非；用转义括号控制优先级：

```bash
find . -type f \( -name '*.c' -o -name '*.cpp' \) -print
find . -path './.git' -prune -o -type f -print
find . -type f -name '*.txt' -exec wc -l {} +
```

`-exec ... {} +` 尽量一次传入多个文件；`-exec ... {} \;` 每个文件执行一次。不要盲目使用 `-delete`；先使用完全相同的筛选条件加 `-print` 检查。

```bash
sudo apt install plocate fd-find ripgrep   # Ubuntu/Debian，可选工具
locate notes.md                            # 索引查询
sudo updatedb                              # 手动更新索引（通常有定时任务）
fdfind -e cpp                              # Ubuntu/Debian 常用可执行名
rg --files                                 # 搜索工具列出可见文件
```

`fd` 在 Debian/Ubuntu 包中通常叫 `fdfind`；其他系统可能直接叫 `fd`。`rg` 和 `fd` 默认可能跳过隐藏文件及忽略规则中的文件。

---

## 2. 文件内容、文本编辑与数据处理

### 2.1 查看内容

| 命令 | 作用 | 示例 |
|---|---|---|
| `cat` | 输出、拼接文本 | `cat a.txt b.txt` |
| `cat -n` | 加行号 | `cat -n main.cpp` |
| `tac` | 按行逆序输出 | `tac app.log` |
| `less` | 分页阅读 | `less -N large.log` |
| `head` | 查看开头 | `head -n 20 file.txt` |
| `tail` | 查看末尾 | `tail -n 50 app.log` |
| `tail -f` | 跟踪打开的文件 | `tail -f app.log` |
| `tail -F` | 按文件名跟踪并重试 | `tail -F app.log`，适合常见日志轮转 |
| `nl` | 编号输出 | `nl -ba file.txt` |
| `wc` | 统计 | `wc -l file.txt` 行数，`-w` 词数，`-c` 字节，`-m` 字符 |
| `od` | 八进制/其他格式查看 | `od -An -tx1 file.bin` |
| `xxd` | 十六进制查看 | `xxd -l 64 file.bin`（可能需安装） |
| `strings` | 提取可打印字符 | `strings program` |
| `iconv` | 文本编码转换 | `iconv -f GB18030 -t UTF-8 old.txt > new.txt` |

`wc -l` 实际统计换行符数量；若最后一行没有换行符，可能比视觉行数少一。`file` 的编码识别是推测，遇到重要数据应先确认原始编码并保留备份。

### 2.2 grep 与正则表达式

```bash
grep -n 'error' app.log          # 输出行号
grep -in 'warning' app.log       # 忽略大小写
grep -v '^#' config.txt           # 排除注释行
grep -F 'a+b' file.txt            # 按字面量匹配，不解析正则
grep -E 'ERROR|WARN' app.log      # 扩展正则，匹配二选一
grep -C 3 'Exception' app.log    # 同时输出上下文各 3 行
grep -RIn --include='*.cpp' 'TODO' src/
```

| 正则 | 意义 |
|---|---|
| `^`、`$` | 行首、行尾 |
| `.` | 任意单个字符（通常不含换行） |
| `[abc]` | a、b、c 中任意一个 |
| `[^abc]` | 不属于该字符集合 |
| `[0-9]` | 数字范围 |
| `[[:space:]]` | 空白字符类 |
| `*` | 前一模式出现 0 次或更多 |
| `+`、`?` | 扩展正则中前一模式至少一次、零或一次 |
| `a\|b` | 扩展正则中二选一 |
| `(abc){2}` | 扩展正则中模式重复两次 |

Shell 通配符与正则表达式不同。`*.cpp` 是 Shell 文件名模式，`.*\.cpp$` 是匹配文本末尾为 `.cpp` 的正则。应给正则加单引号，防止 Shell 抢先展开。

`grep` 通常返回 0 表示有匹配，1 表示没有匹配，2 表示错误。自动化脚本不要把“没有匹配”一概当系统故障。

### 2.3 排序、去重、拆列与转换

```bash
sort names.txt                     # 按当前 locale 排序
LC_ALL=C sort names.txt             # 按 C locale，适合可复现的字节排序
sort -n numbers.txt                 # 数值排序
sort -h sizes.txt                   # 适合 2K、10M 等大小
sort -t, -k2,2n data.txt            # 按第 2 个逗号字段数值排序
sort names.txt | uniq -c | sort -nr  # 统计出现次数
sort -u names.txt                   # 排序并去重
cut -d: -f1,3 /etc/passwd           # 提取用户名与 UID
tr '[:lower:]' '[:upper:]' < hello.txt
tr -s ' ' < text.txt                # 压缩连续空格
paste a.txt b.txt                   # 按行并排合并
join a.sorted b.sorted              # 默认按第 1 字段连接，输入须符合排序条件
comm -12 a.sorted b.sorted          # 已排序文件的共有行
```

`uniq` 只比较相邻行。`cut -d,`、`awk -F,` 适合简单的逗号分隔文本，不是完整 CSV 解析器；遇到带引号、内嵌逗号或换行的真实 CSV，应使用 Python 的 `csv` 模块等专用解析器。

### 2.4 sed 流编辑器

`sed` 读取输入并按规则生成输出，默认不修改原文件。

```bash
sed -n '1,10p' file.txt            # 输出第 1—10 行
sed 's/old/new/' file.txt           # 每行替换首次匹配
sed 's/old/new/g' file.txt          # 每行替换全部匹配
sed '/^[[:space:]]*$/d' file.txt   # 删除空白行（只输出结果）
sed -E 's/[0-9]+/[NUMBER]/g' file.txt
sed -i.bak 's/old/new/g' file.txt   # GNU sed 原地编辑，同时生成备份
```

> [!warning] GNU 与 BSD 差别
> Linux 的 GNU sed 常使用 `-i` 或 `-i.bak`。macOS 的 BSD sed 无备份原地编辑常写 `-i ''`，两者不能机械互换。修改配置前优先预览输出，再保留备份。

### 2.5 awk 文本处理

awk 逐行处理输入，可按字段读取、筛选、计算和汇总。

```bash
awk '{print $1, $3}' table.txt
awk -F: '{print $1, $3}' /etc/passwd
awk 'NR > 1 && $2 >= 60 {print $1, $2}' scores.txt
awk 'NR > 1 {sum += $2; n++} END {if (n) print sum/n}' scores.txt
awk '{count[$1]++} END {for (k in count) print k, count[k]}' data.txt
```

`$0` 是整行，`$1` 是第一字段，`NF` 是当前行字段数，`NR` 是总记录编号。`BEGIN` 在读取之前执行，`END` 在全部读取后执行。默认字段分隔符是连续空白；`-F:` 改为冒号。

### 2.6 diff、patch 和校验

```bash
diff -u old.txt new.txt             # 统一差异格式
diff -ru old_dir new_dir             # 递归比较目录
cmp -s a.bin b.bin                  # 比较二进制，状态 0 为相同
sha256sum file.zip                  # 计算 SHA-256
sha256sum -c SHA256SUMS             # 根据校验清单检查
```

`diff` 状态码 0 表示相同，1 表示不同，大于 1 表示错误。补丁可以由 `diff -u` 生成；应用前使用 `patch --dry-run` 检查，并保存原文件。Git 项目通常用 `git diff`、`git apply --check`。

### 2.7 nano 与 Vim

```bash
nano config.txt
vim main.cpp
```

| 操作 | nano | Vim（普通模式，除非注明） |
|---|---|---|
| 输入 | 直接输入 | `i` 插入，`Esc` 返回普通模式 |
| 保存 | `Ctrl+O`，确认文件名 | `:w` 回车 |
| 退出 | `Ctrl+X` | `:q` 回车 |
| 保存并退出 | 保存后退出 | `:wq` 或 `ZZ` |
| 放弃修改 | 退出时不保存 | `:q!` |
| 搜索 | `Ctrl+W` | `/pattern` 回车，`n` 下一项 |
| 撤销 | 常见为 `Alt+U` | `u` |
| 重做 | 常见为 `Alt+E` | `Ctrl+R` |
| 删除一行 | `Ctrl+K` 剪切 | `dd` |
| 复制一行 | 选择后复制，键位依版本 | `yy` |
| 粘贴 | `Ctrl+U` | `p` |

Vim 的 `:set number` 显示行号，`:set paste` 等设置依版本和使用场景而定。nano 界面底部的 `^` 表示 Ctrl，`M-` 通常表示 Alt/Meta。

---

## 3. Shell：命令组合、变量与终端操作

### 3.1 引号、展开与通配符

```bash
name='My Project'
printf '%s\n' "$name"       # 双引号内变量展开
printf '%s\n' '$name'       # 单引号内保持字面量
printf '%s\n' ./src/*.cpp   # 未引用的 glob 由 Shell 展开
printf '%s\n' "*.cpp"       # 引用后不展开 glob
printf '%s\n' {1..5}        # Bash 大括号展开
printf '%s\n' "$(pwd)"      # 命令替换
printf '%s\n' "$((2+3))"    # 整数算术展开
```

`*` 匹配零个或多个字符，`?` 匹配单字符，`[abc]` 匹配集合中的单字符。Bash 的普通 `*` 不匹配开头为点的隐藏文件，除非配置 `dotglob` 等；不匹配时默认保留原模式（`nullglob`、`failglob` 会改变行为）。

### 3.2 标准输入输出与重定向

每个普通进程通常继承三个文件描述符：0（stdin）、1（stdout）、2（stderr）。这使终端程序可以连接文件与其他程序。

| 符号 | 作用 | 示例 |
|---|---|---|
| `>` | 覆盖输出到文件 | `echo hello > out.txt` |
| `>>` | 追加输出 | `echo world >> out.txt` |
| `<` | 从文件读取输入 | `sort < names.txt` |
| `2>` | 重定向错误输出 | `ls missing 2> errors.log` |
| `2>&1` | 把 stderr 指向当前 stdout | `command > all.log 2>&1` |
| `&>` | Bash 中同时重定向两者 | `command &> all.log` |
| `\|` | 管道连接 stdout 与下一个 stdin | `ps aux \| less` |
| `\|&` | Bash 中将 stdout、stderr 一起送入管道 | `command \|& tee log.txt` |
| `tee` | 一边输出，一边写入文件 | `command \| tee result.txt` |
| `/dev/null` | 丢弃数据 | `command > /dev/null` |

重定向的顺序有意义：`command > all.log 2>&1` 把两种输出都写入文件；`command 2>&1 > all.log` 先让 stderr 指向原 stdout，再改变 stdout，stderr 不一定进入文件。

> [!warning] `>` 会先截断目标文件
> 即使后续命令执行失败，目标文件也可能已被清空。不要写 `sort names.txt > names.txt`。可使用 `sort -o names.txt names.txt`（GNU sort 支持），或先输出至另一个临时文件再检查与替换。

写入受保护文件时，`sudo echo ... > /etc/...` 可能失败，因为重定向由当前 Shell 执行。经过确认后可以使用 `sudo tee`，更推荐 `sudoedit` 修改配置，避免盲目覆盖。

### 3.3 命令执行顺序和退出状态

| 写法 | 含义 |
|---|---|
| `a; b` | 先 a 后 b，不以 a 成功为前提 |
| `a && b` | a 成功才执行 b |
| `a \|\| b` | a 失败才执行 b |
| `a &` | 在后台启动 a |
| `(a; b)` | 在子 Shell 中执行 |
| `{ a; b; }` | 在当前 Shell 中组合执行 |
| `$?` | 最近命令的退出状态 |
| `$!` | 最近后台任务的 PID |

```bash
mkdir -p build && cd build
command -v gcc >/dev/null && gcc --version
ls missing || printf '目标不存在或无法访问\n' >&2
```

通常状态码 0 为成功，非零为失败或特殊结果。Bash 默认管道状态是最后一个命令的状态；`set -o pipefail` 可使前面失败的命令影响管道状态。`PIPESTATUS` 可读取最近管道的各个退出状态，应立即保存。

### 3.4 变量、环境与 PATH

```bash
PROJECT="$HOME/projects/demo"    # Shell 变量，等号两侧不能留空格
export PROJECT                   # 导出给子进程
printenv PROJECT
printenv PATH
printf '%s\n' "$PATH" | tr ':' '\n'
export PATH="$HOME/.local/bin:$PATH"
unset PROJECT
```

`PATH` 是以冒号分隔的可执行文件搜索目录列表，从左往右查找。当前目录默认通常不在 PATH 中，因此执行当前目录的程序写 `./program`。

`export` 不会永久修改系统；它作用于当前 Shell 和此后创建的子进程。Bash 常见配置文件：交互式非登录 Shell 读取 `~/.bashrc`；登录 Shell 先读取 `/etc/profile`，再读取 `~/.bash_profile`、`~/.bash_login`、`~/.profile` 中第一个存在且可读的文件。Ubuntu 的默认配置通常在合适位置加载 `.bashrc`。不要把所有配置文件无条件互相 source，避免递归。

```bash
nano ~/.bashrc                   # 修改交互式 Bash 配置
source ~/.bashrc                 # 在当前 Shell 中重新加载
alias ll='ls -lah'
alias gs='git status -sb'
unalias ll
```

`source script.sh` 在当前 Shell 执行，可改变当前目录和环境变量；`bash script.sh` 在子进程中执行。不要 source 来源不可信的脚本。

### 3.5 历史、快捷键、任务控制

| 操作 | 含义 |
|---|---|
| `Tab` | 补全命令、文件名（依配置） |
| `Ctrl+A` / `Ctrl+E` | 移到行首/末尾（默认 Emacs 模式） |
| `Ctrl+U` / `Ctrl+K` | 删除光标前/后的行内容 |
| `Ctrl+W` | 删除光标前一个词 |
| `Ctrl+R` | 反向搜索历史 |
| `Ctrl+L` | 清屏重绘 |
| `Ctrl+C` | 通常发送 SIGINT，中断前台程序 |
| `Ctrl+Z` | 通常发送 SIGTSTP，暂停前台程序 |
| `Ctrl+D` | 空输入时通常结束输入或退出 Shell |
| `Ctrl+S` / `Ctrl+Q` | 某些终端启用流控时暂停/恢复输出 |
| `history` | 查看历史 |
| `jobs -l` | 查看当前 Shell 的任务 |
| `bg %1` | 让任务 1 在后台继续 |
| `fg %1` | 将任务 1 切换到前台 |
| `wait PID` | 等待指定子进程 |

`Ctrl+C` 与 `Ctrl+Z` 不相同：前者通常请求中断，后者只是暂停。暂停的程序仍占用系统资源。

`nohup command > task.log 2>&1 &` 可使程序忽略挂断信号，但不是服务管理器，仍可能因会话管理或其他原因结束。长期运行的系统服务应考虑 systemd；交互任务可使用 tmux。

---

## 4. 软件包管理与安装

### 4.1 Ubuntu/Debian 的 APT 与 dpkg

APT 管理软件源、依赖和安装事务；dpkg 操作本地 Debian 软件包数据库，不会自行从软件源解决缺失依赖。

| 命令 | 作用 |
|---|---|
| `sudo apt update` | 刷新软件包索引，不会升级所有软件 |
| `apt list --upgradable` | 查看可升级软件包 |
| `sudo apt upgrade` | 安装正常升级；不移除已安装包 |
| `sudo apt full-upgrade` | 允许为解决升级依赖而移除包，先审查计划 |
| `apt search nginx` | 搜索包 |
| `apt show nginx` | 查看包说明与依赖 |
| `apt policy nginx` | 查看安装版本、候选版本与来源 |
| `sudo apt install nginx` | 安装软件 |
| `sudo apt install ./package.deb` | 安装本地 deb，并尝试解决依赖 |
| `sudo apt remove nginx` | 移除包，通常保留系统级配置 |
| `sudo apt purge nginx` | 移除包及其登记的配置，不等于清除全部用户数据 |
| `sudo apt autoremove --dry-run` | 预览自动清理依赖 |
| `sudo apt clean` | 删除下载的软件包缓存 |
| `dpkg -l` | 查看软件包数据库记录 |
| `dpkg -L bash` | 列出已安装 bash 包提供的文件 |
| `dpkg -S /usr/bin/bash` | 查询文件属于哪个包（以实际登记路径为准） |
| `dpkg -s bash` | 查看包状态 |
| `dpkg-deb -I package.deb` | 查看本地 deb 的元数据 |
| `apt-mark showmanual` | 查看手动安装的包 |

```bash
sudo apt update
sudo apt install build-essential gdb cmake git curl
apt policy gcc
```

`apt` 适合交互，自动化脚本可选更稳定的 `apt-get` 命令行接口。不要为了解决一个安装问题就随意禁用签名校验或混用不兼容发行版的软件源。

### 4.2 APT 软件源与故障处理

软件源配置常位于 `/etc/apt/sources.list`、`/etc/apt/sources.list.d/`；较新的 Ubuntu 安装可能以 `.sources`（deb822 格式）为主。使用 `apt policy` 检查候选版本来自哪个源。第三方源应依照官方说明配置独立签名密钥及 `Signed-By`，不要将陌生密钥全局信任。

若安装中断或存在依赖问题，可先检查是否还有正常运行的 apt/dpkg 任务。确认没有其他安装进程后，再按错误类型处理：

```bash
ps -ef | grep -E '[a]pt|[d]pkg'
sudo dpkg --audit                 # 检查不完整的安装状态
sudo dpkg --configure -a           # 配置已解包但未配置的包
sudo apt --fix-broken install      # 尝试修复依赖，先审查计划
```

不要直接删除 APT 锁文件；锁可能正由其他进程持有。若 DNS 或镜像访问失败，先按网络章节排查。

### 4.3 其他发行版

| 操作 | Ubuntu/Debian | Fedora/RHEL 系 | Arch Linux |
|---|---|---|---|
| 安装 | `sudo apt install 包名` | `sudo dnf install 包名` | `sudo pacman -S 包名` |
| 更新系统 | `sudo apt update` 后 `sudo apt upgrade` | `sudo dnf upgrade` | `sudo pacman -Syu` |
| 搜索 | `apt search 关键词` | `dnf search 关键词` | `pacman -Ss 关键词` |
| 卸载 | `sudo apt remove 包名` | `sudo dnf remove 包名` | `sudo pacman -R 包名` |
| 查看包文件 | `dpkg -L 包名` | `rpm -ql 包名` | `pacman -Ql 包名` |
| 查询已安装 | `dpkg -l` | `rpm -qa` | `pacman -Q` |
| 查文件归属 | `dpkg -S 路径` | `rpm -qf 路径` | `pacman -Qo 路径` |

Arch 是滚动发行版，避免 `pacman -Sy` 之后单独安装包而形成不受支持的部分升级；一般使用完整同步升级流程。RHEL 系较旧环境还可能使用 yum；不同发行版的软件包名称、服务名和仓库策略存在差异。

### 4.4 Snap、Flatpak、AppImage

```bash
snap list
snap find 关键词
sudo snap install 软件包
sudo snap refresh 软件包
sudo snap remove 软件包
flatpak list
flatpak search 关键词
flatpak install flathub 应用ID
flatpak run 应用ID
flatpak update
flatpak uninstall 应用ID
```

Snap 和 Flatpak 需要各自运行时、仓库或系统服务。安装来源、权限和文件访问范围不同于 APT。AppImage 通常为独立可执行文件，下载可信文件后可 `chmod u+x App.AppImage` 再 `./App.AppImage`，但有些 AppImage 需要 FUSE 等依赖；不会天然成为系统级软件包。

---

## 5. 用户、用户组与权限

### 5.1 用户身份与账户

```bash
whoami                       # 当前有效用户名
id                           # UID、GID、附加组
id alice                     # 指定账户（须存在）
who                          # 已登记登录会话
w                            # 用户、会话和活动
getent passwd alice          # 查询账户（包含 NSS 提供的账户）
getent group sudo            # 查询组
last -n 10                   # 最近登录记录（视系统记录）
```

Linux 使用 UID 识别用户，GID 识别组。root 的 UID 为 0。系统服务通常有专门账户，不能看到名称就删除。

| 命令 | 作用 |
|---|---|
| `sudo adduser alice` | Ubuntu/Debian 交互式创建用户及主目录 |
| `sudo useradd -m -s /bin/bash alice` | 低层工具，创建账户、主目录与 Shell |
| `sudo passwd alice` | 设置或修改密码 |
| `sudo groupadd developers` | 创建组 |
| `sudo usermod -aG developers alice` | 将用户追加到附加组 |
| `sudo gpasswd -d alice developers` | 从附加组移除 |
| `sudo usermod -s /bin/bash alice` | 修改登录 Shell |
| `sudo chage -l alice` | 查看密码期限 |
| `sudo userdel alice` | 删除账户（先确认数据和服务依赖） |
| `sudo userdel -r alice` | 同时尝试删除主目录和邮件池，高风险 |

`usermod -G` 不带 `-a` 会替换附加组列表，可能移除已有权限。新增组后通常重新登录才能让会话获得新组身份，`newgrp` 可以启动使用指定组的 Shell。

### 5.2 su、sudo 与配置

`su - alice` 切换到 alice 的登录 Shell；`sudo -u alice command` 在授权范围内以 alice 执行单条命令。`sudo -i` 启动 root 登录 Shell，管理任务完成后应退出。

```bash
sudo -l                      # 查看授权规则
sudo -k                      # 使缓存的凭据失效
sudoedit /etc/hosts          # 通过 sudo 的安全编辑流程修改文件
sudo visudo                  # 编辑 sudoers 并校验语法
```

不要直接编辑 `/etc/sudoers` 而不校验；语法错误可能使管理操作失效。Ubuntu/Debian 常使用 sudo 组，其他发行版可能使用 wheel。具体授权由 sudoers 决定，而不是组名本身。

### 5.3 rwx 权限的具体含义

`ls -l` 例如 `-rwxr-xr--`，首字符表示文件类型，后九位分成所有者（u）、所属组（g）、其他人（o）三组。

| 权限 | 普通文件 | 目录 |
|---|---|---|
| `r` | 读取内容 | 列出目录项名称 |
| `w` | 修改内容 | 创建、删除、重命名目录项（通常还需 x） |
| `x` | 执行文件（还需其他条件） | 进入、通过目录访问已知名称 |

数字表示法：r=4，w=2，x=1。`755` 表示 `rwxr-xr-x`，`644` 表示 `rw-r--r--`，`600` 表示 `rw-------`。

```bash
chmod u+x script.sh
chmod go-w config.txt
chmod 640 config.txt
chmod 700 private_dir
chmod 600 private_key
ls -l config.txt
```

目录中删除文件主要取决于父目录权限、sticky bit 等，并不完全由文件自身是否可写决定。不要用 `chmod -R 777` 处理 Permission denied，应检查真正缺失的权限。

### 5.4 所有权、默认权限与特殊位

```bash
sudo chown alice:developers config.txt
sudo chgrp developers config.txt
umask                        # 查看默认掩码
umask 027                    # 当前 Shell 中设置掩码
namei -l /path/to/file         # 逐层查看路径的权限（需工具）
```

umask 会屏蔽新文件创建请求中的权限位。常见程序请求普通文件 666、目录 777；若 umask 为 027，则常得到文件 640、目录 750。不是简单的十进制减法，程序也可能自行请求更严格权限。

特殊位：setuid、setgid、sticky bit 分别对应八进制高位 4、2、1。共享目录常用 setgid 保持新文件的组继承；`/tmp` 常用 sticky bit 限制用户删除其他用户的文件。不要给未知可执行文件设置 setuid。

```bash
ls -ld /tmp                   # 常见 drwxrwxrwt
getfacl config.txt            # ACL 查看（可能需安装 acl）
setfacl -m u:alice:r-- config.txt # 示例：授予 alice 读权限
getfacl config.txt            # 检查 ACL 与 mask
```

ACL 可补充传统 u/g/o 权限。实际有效权限还受 ACL mask、挂载选项、SELinux/AppArmor、不可变属性等限制。

---

## 6. 进程、任务与系统资源

### 6.1 进程与 PID

进程是正在运行的程序实例，每个进程有 PID。父进程通过 PPID 标识，进程还具有用户身份、状态、资源和打开的文件。一个程序可以同时对应多个进程。

| 命令 | 用途 | 示例 |
|---|---|---|
| `ps` | 当前进程快照 | `ps aux` 或 `ps -ef` |
| `ps -p` | 查询特定 PID | `ps -p 1234 -o pid,ppid,user,stat,%cpu,%mem,args` |
| `pstree` | 进程树 | `pstree -p`（可能需安装 psmisc） |
| `pgrep` | 按名称等条件查 PID | `pgrep -a nginx` |
| `pidof` | 查询指定程序的 PID | `pidof bash` |
| `top` | 实时资源监控 | `top`，按 `q` 退出 |
| `htop` | 交互式资源监控 | `htop`（需安装） |
| `lsof` | 查看打开文件、套接字 | `sudo lsof -p 1234` |
| `fuser` | 查询使用文件或套接字的进程 | `sudo fuser -v 8080/tcp` |
| `pmap` | 进程内存映射 | `pmap -x 1234` |

```bash
ps -eo pid,ppid,user,stat,%cpu,%mem,comm --sort=-%cpu | head -n 15
ps -eo pid,user,rss,comm --sort=-rss | head -n 15
```

`ps` 的 CPU 比率不是瞬时采样，`top` 更适合观察短期变化。RSS 为驻留内存，不可将多个进程 RSS 简单相加作为系统实际占用，因为共享内存可能重复计入。

常见进程状态：R（运行或可运行）、S（可中断睡眠）、D（不可中断睡眠，常见于等待 I/O）、T（停止）、Z（僵尸，已经结束但尚未被父进程回收）。僵尸进程已经不再运行，直接对它发送 KILL 不能解决回收问题。

### 6.2 信号与结束进程

```bash
kill -l                      # 列出信号
kill -TERM 1234              # 请求正常结束
kill -INT 1234               # 请求中断
kill -STOP 1234              # 暂停
kill -CONT 1234              # 恢复
kill -KILL 1234              # 强制终止：最后手段
```

TERM 可被程序捕获，程序有机会保存数据、关闭连接；KILL 不可捕获，无法执行正常清理。处于某些不可中断等待的进程即使收到 KILL，也可能要等内核操作返回才结束。

`pkill` 按匹配条件向多个进程发信号。先 `pgrep -a -x 程序名` 查看命中对象，再考虑 `pkill -TERM -x 程序名`。同名程序可能属于其他业务，管理员执行时尤需谨慎。对由 systemd 管理的服务，优先 `systemctl stop 服务名`，避免进程退出后被服务管理器立即拉起。

### 6.3 调度优先级和后台任务

```bash
nice -n 10 ./program        # 以较低 CPU 调度优先级启动（普通用户通常只能降低）
renice -n 10 -p 1234        # 调整进程 nice 值
ionice -p 1234              # 查看 I/O 调度优先级（效果取决于调度器）
time ./program              # 测量实际耗时与 CPU 时间
timeout 30s ./program      # 最多运行 30 秒，默认超时发送 TERM
```

nice 常见范围 -20 至 19，数值越大通常 CPU 优先级越低，不是限制 CPU 使用率的硬上限。需要严格限制 CPU 或内存时，应使用 cgroups、容器资源配置或 systemd 的 `CPUQuota=`、`MemoryMax=` 等。

### 6.4 CPU、内存、负载与 I/O

| 命令 | 用途 |
|---|---|
| `uptime` | 启动时间、1/5/15 分钟负载平均值 |
| `nproc` | 当前进程可用处理器数量 |
| `lscpu` | CPU 架构、核心、线程等 |
| `free -h` | 内存、交换空间与 available 估计 |
| `vmstat 1 5` | 进程、内存、交换、CPU、I/O 采样 |
| `mpstat -P ALL 1 5` | 各 CPU 核心利用率（sysstat） |
| `iostat -xz 1 5` | 磁盘 I/O 统计（sysstat） |
| `pidstat 1 5` | 进程级资源统计（sysstat） |
| `swapon --show` | 当前启用的交换设备 |
| `cat /proc/meminfo` | 详细内存信息 |
| `cat /proc/loadavg` | 负载平均值及任务信息 |

Linux 会把空闲内存用作文件缓存。`free` 中的 `free` 很低不一定表示内存不足；通常结合 `available`、swap 变化、OOM 日志和响应情况判断。

负载平均值不是 CPU 百分比，它也统计某些不可中断等待的任务。在 4 核机器上长期高于 4 的负载可能提示资源竞争，但还应分析 CPU 与磁盘 I/O。`vmstat`、`iostat` 的第一份输出通常包含自开机以来统计，后续才是间隔采样；不要混淆。

### 6.5 tmux：断开连接后继续交互任务

```bash
sudo apt install tmux
tmux new -s work
tmux ls
tmux attach -t work
```

tmux 默认前缀为 `Ctrl+B`，随后按 `d` 分离会话、`c` 新建窗口、`n` 下一窗口、`p` 上一窗口、`%` 左右分屏、`"` 上下分屏、方向键切换面板。分离后任务仍在 tmux 会话中运行；服务器重启则通常不会保留正在运行的进程。

---

## 7. 系统信息、硬件、日期和启动

| 命令 | 功能 |
|---|---|
| `hostname` | 当前主机名 |
| `hostnamectl` | systemd 系统上的主机、系统与虚拟化信息 |
| `uname -a` | 内核、架构等综合信息 |
| `cat /etc/os-release` | 发行版信息 |
| `lsb_release -a` | 发行版信息（可能需安装） |
| `lspci -nnk` | PCI 设备、设备 ID 与驱动（pciutils） |
| `lsusb` | USB 设备（usbutils） |
| `lsmod` | 已加载内核模块 |
| `modinfo 模块名` | 内核模块的说明和参数 |
| `sudo dmidecode -t system` | 固件提供的系统硬件信息（可能需安装） |
| `sensors` | 温度等硬件传感器（lm-sensors，依设备而定） |
| `systemd-detect-virt` | 检测虚拟化环境 |
| `locale` | 当前区域和语言设置 |
| `locale -a` | 可用 locale |
| `date` | 当前本地时间 |
| `date -u` | UTC 时间 |
| `date '+%F %T %z'` | 自定义时间格式 |
| `date -d 'yesterday'` | GNU date 解析相对日期 |
| `timedatectl` | 时区和时间同步状态 |

```bash
timedatectl list-timezones | grep -F Asia/
sudo timedatectl set-timezone Asia/Singapore
```

改变时区通常只影响时间显示及相关计划任务的解释，不会凭空改变真实时间。时间同步服务可能是 systemd-timesyncd、chronyd 或其他实现。

```bash
systemctl status systemd-timesyncd  # 仅当系统使用该服务
chronyc tracking                   # 仅当安装并运行 chrony
```

系统关闭和重启需要确认业务影响、保存数据并确认是在预期的本地机或服务器上执行。systemd 系统常用 `sudo systemctl reboot`、`sudo systemctl poweroff`；传统命令有 `sudo shutdown -h +10`（10 分钟后关闭）与 `sudo shutdown -c`（尝试取消尚未执行的 shutdown）。远程重启前确认控制台与网络恢复方案。

---

## 8. systemd 服务、启动与日志

### 8.1 systemctl

多数现代 Ubuntu/Debian、Fedora 等发行版使用 systemd。WSL、容器或精简系统不一定运行 systemd，先用 `ps -p 1 -o comm=` 检查 PID 1。

| 命令 | 作用 |
|---|---|
| `systemctl list-units --type=service` | 当前加载的活动等服务单元 |
| `systemctl list-units --failed` | 失败单元 |
| `systemctl list-unit-files --type=service` | 已安装服务单元文件及启用状态 |
| `systemctl status nginx` | 查看状态及近期日志 |
| `systemctl is-active nginx` | 查询是否 active |
| `systemctl is-enabled nginx` | 查询开机启用等状态 |
| `sudo systemctl start nginx` | 启动 |
| `sudo systemctl stop nginx` | 停止 |
| `sudo systemctl restart nginx` | 停止并重新启动 |
| `sudo systemctl reload nginx` | 请求服务重新加载自身配置（须支持） |
| `sudo systemctl enable nginx` | 设置开机等目标依赖，通常不立即启动 |
| `sudo systemctl enable --now nginx` | 启用并立即启动 |
| `sudo systemctl disable --now nginx` | 禁用相应启动链接并停止 |
| `systemctl cat nginx` | 查看单元文件与 drop-in |
| `systemctl show nginx -p MainPID -p ActiveState` | 查询属性 |
| `sudo systemctl daemon-reload` | 让 systemd 重新读取单元文件 |

`enable` 与 `start` 分别解决下次启动和此刻运行的问题。`daemon-reload` 不是重启服务；修改单元文件后往往还需要重启该服务。`reload` 则是服务自身重新读取配置，不能用于所有服务。

### 8.2 自定义服务示例

假设已经存在 `/home/alice/demo/app.py`，账户 alice 及 Python 虚拟环境也真实存在。服务不需要 root 权限时应使用普通服务账户。下面只是演示单元结构，不应直接在其他机器原样启动。

在 `/etc/systemd/system/demo.service` 中写入：

```ini
[Unit]
Description=Demo Python service
After=network.target

[Service]
Type=simple
User=alice
WorkingDirectory=/home/alice/demo
ExecStart=/home/alice/demo/.venv/bin/python /home/alice/demo/app.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemd-analyze verify /etc/systemd/system/demo.service
sudo systemctl daemon-reload
sudo systemctl start demo.service
systemctl status demo.service
sudo journalctl -u demo.service -n 50 --no-pager
sudo systemctl enable demo.service  # 确认可正常运行后再启用
```

`ExecStart` 默认不是一段由 Shell 解析的完整命令，管道、重定向、`~` 展开等不能直接照搬到服务定义。确需 Shell 时使用明确的脚本或 Shell 调用，并管理好参数、权限、日志和退出状态。`After=network.target` 只表达启动顺序，并不保证网络已经可用。

### 8.3 journalctl 与传统日志

```bash
journalctl -b                       # 当前启动周期日志
journalctl -b -1                    # 上一个启动周期（须保留相应日志）
journalctl --list-boots             # 已保存的启动记录
sudo journalctl -u ssh -n 100       # Ubuntu 常见 ssh.service
sudo journalctl -u nginx --since '1 hour ago'
sudo journalctl -u nginx -f         # 实时跟踪服务日志
sudo journalctl -p err -b           # 本次启动中 error 及更严重级别
sudo journalctl -k -b               # 内核日志
sudo journalctl --disk-usage        # journal 占用
```

部分系统使用 `/var/log/syslog`、`/var/log/auth.log`、`/var/log/kern.log`，另一些主要使用 journal 或其他日志系统。不要假定这些文件必然存在。

```bash
ls -lh /var/log
sudo dmesg -T | tail -n 50
sudo tail -F /var/log/syslog        # 仅在该文件存在时
```

`dmesg` 读取内核环形缓冲区，权限可能受限，`-T` 的人类可读时间转换可能受时钟变化或挂起影响。分析历史事件时可用 journal 中的时间戳辅助。

若日志占用过大，先确认服务是否异常重复报错，再检查日志策略。`sudo journalctl --vacuum-time=14d` 会删除超过指定期限的归档日志（不直接删除活动日志）；涉及审计记录时必须遵守保留策略。使用 logrotate 管理传统日志时，应检查 `/etc/logrotate.conf` 和 `/etc/logrotate.d/`，不能简单删除正在写入的日志文件。

### 8.4 启动故障初查

```bash
systemd-analyze                     # 启动耗时概况
systemd-analyze blame              # 单元初始化耗时（不是严格因果排序）
systemd-analyze critical-chain
systemctl --failed
sudo journalctl -b -p err
```

服务启动失败，依次检查：服务状态、配置语法、日志、监听端口、运行身份与权限、依赖服务、环境变量及工作目录。不要只反复执行 restart。

---

## 9. 磁盘、分区、文件系统与挂载

### 9.1 磁盘与目录使用量

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS,MODEL
lsblk -f
findmnt
findmnt -T "$HOME"
df -hT
df -ih
du -sh "$HOME"
du -h --max-depth=1 "$HOME" | sort -h
sudo du -xhd1 /var | sort -h
```

`df` 从文件系统角度报告已使用、可用容量；`du` 累计可遍历文件的占用块数。二者不同的常见原因：已删除但仍被进程打开的文件、权限不足、文件系统保留块、稀疏文件、快照等。`df -i` 检查 inode 使用量，磁盘有剩余容量却无法新建文件时尤其有用。

```bash
sudo lsof +L1                 # 查找已删除但仍打开的文件
find "$HOME" -type f -size +500M -print
```

可先安装 `ncdu` 交互查看：`sudo apt install ncdu` 后 `ncdu "$HOME"`。避免在未确认目录用途前使用 ncdu 的删除功能。

### 9.2 设备名与文件系统

常见设备示例：`/dev/sda` 整块 SCSI/SATA 类磁盘，`/dev/sda1` 第 1 个分区；`/dev/nvme0n1` NVMe 磁盘，`/dev/nvme0n1p1` 分区；`/dev/vda` 虚拟磁盘。真实名称可能变化，不能凭设备名推断容量和用途。

```bash
sudo fdisk -l                  # 读取分区表
sudo blkid                     # 读取设备文件系统类型、UUID 等
ls -l /dev/disk/by-uuid/        # 查看 UUID 对应设备链接
sudo smartctl -a /dev/sdX       # 示例设备，先确认；需 smartmontools
```

ext4、XFS、Btrfs 是常见 Linux 文件系统；FAT/exFAT 常用于跨系统移动存储，NTFS 也可通过适当驱动访问。不同文件系统的权限、挂载和修复方法不同。

> [!danger] 分区与格式化
> `fdisk`、`parted`、`mkfs.ext4`、`wipefs`、`dd` 可能破坏设备原数据。尤其不能把磁盘和分区名称混淆，也不能假定 `/dev/sdb` 是 U 盘。先核对型号、容量、UUID、挂载关系，备份后才操作。系统分区的调整宜在虚拟机快照或可恢复环境中练习。

### 9.3 临时挂载与卸载

挂载是把一个文件系统接入现有目录树。假设已经识别出一个允许读取的 ext4 数据分区 `/dev/sdX1`，且目标目录没有其他重要内容。

```bash
sudo mkdir -p /mnt/data_disk
sudo mount -o ro /dev/sdX1 /mnt/data_disk  # 示例：只读挂载，替换设备名
findmnt /mnt/data_disk
ls -la /mnt/data_disk
cd "$HOME"
sudo umount /mnt/data_disk
```

挂载到已有文件的目录时，原目录内容通常暂时被遮蔽，并非删除；卸载后重新可见。`umount` 拼写没有字母 n。若提示 target is busy，应退出该目录、关闭占用文件的程序，并检查 `sudo fuser -vm /mnt/data_disk` 或 `lsof`。不要习惯性使用强制或延迟卸载掩盖占用问题。

### 9.4 /etc/fstab 自动挂载

```bash
sudo blkid
findmnt --fstab
sudoedit /etc/fstab
```

一行示意（UUID 必须替换，不能直接复制进真实配置）：

```text
UUID=实际文件系统UUID  /mnt/data_disk  ext4  defaults,nofail  0  2
```

六字段分别为设备标识、挂载点、文件系统类型、选项、dump 标记、开机 fsck 次序。使用 UUID 通常比固定 `/dev/sdX1` 稳定。`nofail` 适合部分非关键数据盘，不适用于任何挂载都随意忽略失败的场景。

修改前备份，检查挂载点与 UUID，并在适用系统中执行：

```bash
sudo findmnt --verify --verbose
sudo systemctl daemon-reload
sudo mount -a                       # 会尝试挂载 fstab 项，先检查配置
findmnt /mnt/data_disk
```

`findmnt --verify` 是检查，不保证所有设备、权限及网络条件均能成功挂载。关键系统盘或远程服务器配置错误可能造成启动异常。

### 9.5 文件系统修复、LVM 与交换空间

`fsck` 是文件系统检查工具的前端。对 ext4 等通常需要在未挂载状态下检查或修复，根文件系统可能需要恢复环境。XFS 使用相应的 `xfs_repair`；Btrfs 有自身工具，不能一概使用 ext4 的处理方法。不要对已挂载的可写文件系统盲目执行修复，也不要不加判断地使用自动同意修复参数。

LVM 将物理卷（PV）组成卷组（VG），再划分逻辑卷（LV），有利于灵活调整存储。

```bash
sudo pvs
sudo vgs
sudo lvs -a -o +devices
lsblk -f
```

扩容需要区分底层磁盘、分区、PV、LV、文件系统几层，扩容 LV 不一定自动扩容文件系统。缩容更危险，且部分文件系统不支持缩小，应查阅实际文件系统文档并备份。

`swapon --show` 查看 swap；`free -h` 查看使用量。增加 swap 文件时须考虑权限 600、文件系统是否支持该方式、空洞和 CoW 限制、休眠配置等，不能随意将现有重要文件用于 `mkswap`。

---

## 10. 压缩、归档、备份和同步

### 10.1 tar、gzip、xz、zip

| 命令 | 作用 |
|---|---|
| `tar -cf project.tar project/` | 创建不压缩归档 |
| `tar -czf project.tar.gz project/` | gzip 压缩归档 |
| `tar -cjf project.tar.bz2 project/` | bzip2 压缩归档 |
| `tar -cJf project.tar.xz project/` | xz 压缩归档 |
| `tar --zstd -cf project.tar.zst project/` | zstd 压缩（需支持） |
| `tar -tf project.tar.gz` | GNU tar 通常可自动识别压缩格式并列出内容 |
| `tar -xf project.tar.gz -C restored/` | 解压到已存在目录 |
| `gzip -k report.txt` | 压缩单个文件并保留原件 |
| `gunzip -k report.txt.gz` | 解压 gzip 文件并保留原件 |
| `zcat report.txt.gz` | 查看压缩文本，不写出文件 |
| `zip -r project.zip project/` | 创建 ZIP |
| `unzip -l project.zip` | 查看 ZIP 文件列表 |
| `unzip -t project.zip` | 测试 ZIP 完整性 |
| `unzip project.zip -d restored/` | 解压到指定目录 |
| `7z l archive.7z` | 查看 7z 归档（工具名依版本） |

`tar` 主要归档文件和目录，gzip/xz 主要压缩数据流。ZIP 通常将归档与压缩结合。

```bash
mkdir -p restored
tar -tzf project.tar.gz | less
tar -xzf project.tar.gz -C restored/
```

> [!warning] 不可信压缩包
> 先查看成员列表，在空目录中以普通用户身份解压。谨防绝对路径、`..` 路径、符号链接指向外部、极高压缩比和已有文件覆盖。不用 root 解压陌生归档。

### 10.2 rsync 文件同步

```bash
mkdir -p backup
rsync -avhn project/ backup/        # -n 预演，不写入
rsync -avh project/ backup/         # 确认后同步
rsync -avh --exclude='.git/' project/ backup/
rsync -avhn --delete project/ backup/  # 仅预览镜像删除
rsync -avh -e ssh project/ user@server.example.com:/home/user/backup/
```

`project/` 表示同步目录内容；`project` 通常表示同步目录本身，这一差异尤其重要。`--delete` 让目标端删除源端不存在的项目，可能把目标独有的文件全部删掉；默认不要使用。

`-a` 是归档模式，保留多种属性；硬链接、ACL、扩展属性可能需要另加 `-HAX`，且目标文件系统和权限必须支持。`-z` 在网络带宽紧张且数据可压缩时可能有用，已压缩的大文件不一定受益。

### 10.3 简单备份及恢复验证

```bash
mkdir -p "$HOME/backups"
tar -czf "$HOME/backups/project-$(date +%F-%H%M%S).tar.gz" -C "$HOME" project
ls -lh "$HOME/backups"
```

备份不能只做创建不做恢复验证。选取一个归档执行 `tar -tf`，在独立目录中实际解压，对关键文件使用 `sha256sum` 或 `diff` 核对。数据库或正在写入的业务数据应使用适用的一致性备份方式，而不是默认把活动数据目录 tar 一遍就认为可恢复。

长期备份建议考虑版本保留、独立设备或远程副本、访问权限、加密和定期恢复演练。同步不等于备份，错误删除可能同步到全部设备。

---

## 11. 网络接口、IP、路由与 DNS

### 11.1 iproute2：现代 Linux 网络基础工具

```bash
ip -br link                   # 网卡状态和 MAC 概况
ip -br addr                   # IP 地址概况
ip addr show                  # 详细地址
ip -4 addr show               # IPv4
ip -6 addr show               # IPv6
ip route show                 # IPv4 路由
ip -6 route show              # IPv6 路由
ip route get 1.1.1.1          # 查询到目标的路由选择（不实际发包）
ip neigh show                 # 邻居缓存，含 ARP/NDP
ip -s link                    # 网卡收发统计与错误
```

IP 地址描述接口在网络层的地址，默认路由决定没有更具体匹配时的下一跳。`127.0.0.1` 是 IPv4 本机回环地址，`::1` 是 IPv6 回环地址。`0.0.0.0` 在监听语境下通常代表绑定所有本机 IPv4 地址，不是外部客户端要输入的服务器地址。

常见网络接口名：`lo` 回环、`enp...`/`ens...` 有线或虚拟以太网、`wlp...` 无线；具体名称由本机确定，不一定叫 eth0。

传统 `ifconfig`、`route`、`netstat` 来自 net-tools，现代 Linux 优先 `ip` 与 `ss`，旧命令可能未安装。

### 11.2 网络连通性诊断

```bash
ping -c 4 1.1.1.1
ping -c 4 example.com
tracepath example.com
traceroute -n example.com       # 可能需安装 traceroute
getent ahosts example.com
resolvectl status               # 使用 systemd-resolved 的系统
resolvectl query example.com
cat /etc/resolv.conf
```

排查顺序：先检查接口与地址；检查默认路由；测试 IP 连通性；检查域名解析；最后测试具体应用端口及 TLS。单次 ping 失败不等于网站一定不可用，因为 ICMP 可能被屏蔽；ping 成功也不表示 HTTP、SSH 等端口开放。

DNS 查询：

```bash
sudo apt install dnsutils       # Debian/Ubuntu 常见工具包
dig example.com A
dig example.com AAAA
dig example.com MX
dig +short example.com
dig @1.1.1.1 example.com A
nslookup example.com
```

`dig @服务器` 指定该次查询的 DNS 服务器，不会永久改变系统配置。`getent ahosts` 通过系统名称服务流程查询，更接近许多普通应用的实际解析路径；直接 dig 的结果可能不反映 `/etc/hosts`、NSS 或本地解析策略。

`/etc/resolv.conf` 常由 systemd-resolved、NetworkManager 等自动维护，不宜不加判断直接修改。Ubuntu 桌面与服务器的网络管理方式可能不同。

### 11.3 监听端口和连接

```bash
ss -lnt                       # TCP 监听端口
ss -lnu                       # UDP 监听套接字
sudo ss -lntup                # 同时尝试显示进程信息
ss -tn state established      # 已建立的 TCP 连接
sudo ss -lntp 'sport = :8080' # 查询指定本地监听端口
sudo lsof -nP -iTCP:8080 -sTCP:LISTEN
```

`-l` 监听、`-n` 不解析服务名和地址、`-t` TCP、`-u` UDP、`-p` 进程。若只显示 `127.0.0.1:8080`，其他机器通常无法直接连接该监听端口。是否可外部访问还取决于防火墙、路由、云平台安全组及应用自身授权。

### 11.4 Netplan 与 NetworkManager

Ubuntu Server 常使用 Netplan 描述持久网络配置，后端可能为 systemd-networkd 或 NetworkManager。桌面环境常通过 NetworkManager 管理连接。

```bash
ls /etc/netplan
sudo netplan get
nmcli device status            # NetworkManager 系统
nmcli connection show
nmcli device show
networkctl list                # systemd-networkd 等场景
```

DHCP 以太网示例（必须替换接口名，并结合现有 Netplan 文件，不能直接覆盖原配置）：

```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: true
```

静态 IPv4 示意（使用文档专用地址，不能直接用于真实互联网配置）：

```yaml
network:
  version: 2
  ethernets:
    enp0s3:
      dhcp4: false
      addresses:
        - 192.0.2.10/24
      routes:
        - to: default
          via: 192.0.2.1
      nameservers:
        addresses:
          - 192.0.2.53
```

修改前保存旧配置，在有本地控制台和恢复方案的前提下，可使用 `sudo netplan generate` 检查并生成后端配置，再用 `sudo netplan try` 测试和确认；实际生效使用 `sudo netplan apply`。`netplan try` 的自动回退不能取代恢复方案。SSH 会话中变更当前连接使用的网卡可能立即断线。

使用 `ip addr add`、`ip route add` 等手动修改一般是运行时变化，不一定在重启后保留，而且可能被网络管理器覆盖。持久修改应使用系统实际采用的配置工具。

---

## 12. HTTP、下载、远程连接和文件传输

### 12.1 curl 与 wget

```bash
curl -I https://example.com                # HEAD 请求，仅查看响应头
curl -L https://example.com                # 跟随重定向
curl -fL -o page.html https://example.com  # HTTP 错误时失败并下载
curl -v https://example.com                # 详细连接诊断，注意输出可能有敏感数据
curl --connect-timeout 5 --max-time 30 https://example.com
wget -O page.html https://example.com
wget -c https://example.com/file.zip       # 若服务支持，尝试继续下载
```

```bash
curl -sS -o /dev/null -w '%{http_code}\n' https://example.com
curl -H 'Accept: application/json' https://api.example.com/items
curl -H 'Content-Type: application/json' -d '{"name":"demo"}' https://api.example.com/items
```

`-d` 常使 curl 采用 POST。`-I` 发送 HEAD，而非普通 GET，因此某些服务器返回结果可能不同。API URL 为示意，不代表可调用服务。

HTTPS 证书报错时检查系统时间、域名、证书链及代理配置；不要习惯性加 `-k` 跳过验证。下载软件后宜核对发行方提供的签名或 SHA-256。密码、令牌不要直接写进 URL、命令行参数或历史记录。

### 12.2 SSH 远程登录

SSH 支持安全远程登录、命令执行和文件传输。客户端通常为 `openssh-client`，服务器端为 `openssh-server`。

```bash
ssh user@server.example.com
ssh -p 2222 user@server.example.com
ssh -i "$HOME/.ssh/id_ed25519" user@server.example.com
ssh user@server.example.com 'hostname; uptime'
ssh -v user@server.example.com
```

第一次连接时，应通过可信渠道核对服务器主机密钥指纹，而不是直接忽略提示。后续主机密钥变更也需核实原因，例如服务器重装或密钥轮换。不要关闭 StrictHostKeyChecking 以规避未知身份风险。

### 12.3 SSH 密钥与配置

```bash
mkdir -p "$HOME/.ssh"
chmod 700 "$HOME/.ssh"
ssh-keygen -t ed25519 -C 'my-device'  # 交互输入路径和口令，不覆盖已有密钥
ssh-copy-id -i "$HOME/.ssh/id_ed25519.pub" user@server.example.com
```

`.pub` 是公钥，可按需要安装到服务器；不带 `.pub` 的文件通常是私钥，绝不能上传到公开仓库或发送给他人。建议私钥有口令并按实际环境使用 SSH agent。

`~/.ssh/config` 示例：

```sshconfig
Host myserver
    HostName server.example.com
    User alice
    Port 22
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
```

```bash
chmod 600 "$HOME/.ssh/config"
ssh myserver
ssh -G myserver                 # 展开有效客户端配置
ssh-add -l                     # 查看 agent 已载入密钥
```

### 12.4 在 Ubuntu 启用 SSH 服务

```bash
sudo apt update
sudo apt install openssh-server
systemctl status ssh
sudo systemctl enable --now ssh
sudo ss -lntp 'sport = :22'
```

Ubuntu/Debian 服务常叫 `ssh`，Fedora/RHEL 常叫 `sshd`；某些发行版版本可能使用 socket 激活。修改 `/etc/ssh/sshd_config` 或 `/etc/ssh/sshd_config.d/` 前备份，并用 `sudo sshd -t` 检查语法。若要禁用密码登录，应先实际确认密钥登录成功，保留原会话与恢复入口，再修改并按该系统的服务方式重新加载。不能先切断唯一登录途径。

### 12.5 SCP、SFTP 与端口转发

```bash
scp local.txt user@server.example.com:/home/user/
scp user@server.example.com:/home/user/report.txt ./
scp -P 2222 local.txt user@server.example.com:/home/user/
scp -r project user@server.example.com:/home/user/
sftp user@server.example.com
```

在 SFTP 交互中，`ls`/`cd` 作用于远端，`lls`/`lcd` 作用于本地；`put` 上传，`get` 下载，`exit` 退出。注意 scp 使用大写 `-P` 指定端口，而 ssh 使用小写 `-p`。

在有权访问的环境中，可通过 SSH 本地端口转发访问远程服务器的内部服务：

```bash
ssh -N -L 127.0.0.1:8888:127.0.0.1:8080 user@server.example.com
```

这表示本机监听 8888，通过 SSH 把连接转发到远端视角下的 `127.0.0.1:8080`。保持仅绑定回环地址，避免无意向其他机器暴露转发端口。服务本身的认证仍然必要。

---

## 13. 防火墙与基础系统安全

### 13.1 Ubuntu UFW

```bash
sudo ufw status verbose
sudo ufw status numbered
sudo ufw app list
```

UFW 是 Ubuntu 常见的防火墙管理前端。假设你有权管理一台服务器并已经核实 SSH 端口确为 22，且拥有备用控制台，可根据实际需求设置入站规则：

```bash
sudo ufw allow 22/tcp          # 必须按真实管理端口调整
sudo ufw allow 80/tcp          # 仅当需要提供 HTTP
sudo ufw allow 443/tcp         # 仅当需要提供 HTTPS
sudo ufw status numbered
sudo ufw enable                # 确认管理连接不会被阻断后再启用
```

可用 `sudo ufw delete allow 80/tcp` 删除对应的允许规则；也可按 `status numbered` 的编号删除，编号在删除后可能变化。`sudo ufw disable` 会关闭 UFW 管理的防火墙，不是解决所有网络问题的常规措施。

> [!warning] 防火墙不等于服务安全
> 规则开放端口只是允许流量进入，并不负责程序身份验证、TLS、数据库权限或更新修补。云服务器可能还有独立安全组。Docker 等容器网络的端口发布与主机防火墙规则可能相互影响，不能假定 UFW 总能拦住容器发布的全部端口。

Fedora/RHEL 常使用 firewalld：`sudo firewall-cmd --get-active-zones`、`sudo firewall-cmd --list-all` 查看规则。若确实需要开放某个服务，需指定正确区域并区分运行时与 `--permanent` 配置；`--permanent` 的变更通常通过 reload 等机制生效。`sudo nft list ruleset` 可在使用 nftables 的系统上查看规则。不要同时盲目使用不同前端改写同一套规则。

### 13.2 SELinux、AppArmor 与权限诊断

```bash
getenforce                    # SELinux 系统，可能无此命令
sestatus                      # SELinux 状态
sudo aa-status                # Ubuntu AppArmor 状态（依安装情况）
sudo journalctl -k -b | grep -Ei 'apparmor|avc|denied'
```

普通 rwx 权限正确仍可能被强制访问控制、沙箱、只读挂载等拒绝。遇到拒绝时分析日志及对应策略，不建议为方便直接停用 SELinux 或 AppArmor。生产系统应使用最小权限、及时更新、必要的日志和可信软件源。

### 13.3 校验、安全更新与敏感数据

使用 `sha256sum` 验证文件是否与可信发布方公布的摘要一致；只有摘要也来自可信渠道时才有实际意义。签名验证还需要核对签名者密钥是否可信。

```bash
sha256sum downloaded.tar.gz
sha256sum -c SHA256SUMS
sudo apt update
apt list --upgradable
```

配置文件、SSH 私钥、API Token、数据库密码应限制访问权限。日志中可能包含用户名、IP、文件路径和令牌，分享前应脱敏。不要把包含敏感变量的 `env` 或 Shell `set -x` 输出未经检查直接发给他人。

---

## 14. Bash 脚本与自动化

### 14.1 创建并执行脚本

新建 `hello.sh`：

```bash
#!/usr/bin/env bash
printf 'Current directory: %s\n' "$PWD"
printf 'Hello, %s!\n' "${1:-Linux}"
```

```bash
bash -n hello.sh           # 仅检查语法，不执行脚本
bash hello.sh Alice        # 使用 Bash 解释执行
chmod u+x hello.sh         # 添加所有者执行权限
./hello.sh Alice           # 按 shebang 执行
```

第一行 shebang 指定解释器。`#!/usr/bin/env bash` 通过 PATH 搜索 Bash，`#!/bin/bash` 指向固定路径。脚本使用 Bash 特有的数组或 `[[ ]]` 时，不要以 `sh script.sh` 执行；Ubuntu 的 `/bin/sh` 通常指向 dash，并非 Bash。

### 14.2 参数、条件和测试

| 写法 | 意义 |
|---|---|
| `$0` | 脚本名称 |
| `$1`、`$2` | 第一个、第二个位置参数 |
| `$#` | 位置参数数量 |
| `"$@"` | 各参数保持独立地展开，适合传递参数 |
| `"$*"` | 在双引号内把位置参数连接为一个字符串 |
| `${name:-default}` | name 未设置或为空时使用默认值 |
| `${name:?message}` | name 未设置或为空时报错 |

```bash
#!/usr/bin/env bash
if [[ $# -ne 1 ]]; then              # 检查参数数量
    printf 'Usage: %s FILE\n' "$0" >&2
    exit 2
fi
if [[ -f $1 && -r $1 ]]; then         # 普通文件且可读
    wc -l -- "$1"
else
    printf 'Cannot read: %s\n' "$1" >&2
    exit 1
fi
```

常用测试：`-e` 路径存在，`-f` 普通文件，`-d` 目录，`-r` 可读，`-w` 可写，`-x` 可执行或可搜索，`-L` 符号链接，`-s` 文件非空。字符串可用 `-z`（空）、`-n`（非空）；整数用 `-eq`、`-ne`、`-lt`、`-le`、`-gt`、`-ge`。

Bash 的 `[[ ]]` 不同于 POSIX 的 `[ ]`，前者对变量展开有特殊处理。`[ "$n" -gt 0 ]` 中括号和操作符须由空格分隔。`[[ $name == *.txt ]]` 的右侧未引用时可作模式匹配；如果只比较字面值，应加引号。

### 14.3 循环、数组和函数

```bash
for name in Alice Bob Carol; do
    printf '%s\n' "$name"
done

for ((i=1; i<=5; i++)); do
    printf '%d\n' "$i"
done

while IFS= read -r line || [[ -n $line ]]; do
    printf '%s\n' "$line"
done < input.txt
```

最后一种读行方式保留反斜杠及首尾空白，并处理末尾缺少换行的最后一行；无法表示文本中嵌入的 NUL 字节。

```bash
files=("report one.txt" "report two.txt")
for file in "${files[@]}"; do
    printf '%s\n' "$file"
done
```

```bash
show_file() {
    local file=$1                # 函数局部变量
    [[ -f $file ]] || return 1   # 失败时返回非零状态
    head -n 5 -- "$file"
}
show_file hello.txt
```

函数 `return` 用于退出状态，不用于直接返回任意字符串；可用标准输出传递文本，再由调用者使用命令替换。Bash 整数算术不适合一般浮点运算，可使用 awk、bc 或 Python 处理。

### 14.4 安全遍历、xargs 和临时文件

```bash
find . -type f -name '*.txt' -print0 | xargs -0 -r wc -l
```

`-print0` 和 `-0` 使用 NUL 分隔文件名，不怕空格和换行。GNU xargs 的 `-r` 在没有输入时不运行命令。对于 find 的文件操作，`-exec ... {} +` 往往更简单。

```bash
#!/usr/bin/env bash
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT      # 只清理本脚本创建的临时目录
printf 'example\n' > "$work/data.txt"
cat "$work/data.txt"
```

`set -e` 在许多未处理错误时退出，但在条件语句、某些逻辑组合等场景存在例外；不能代替明确的错误检查。`set -u` 报告未定义变量，`pipefail` 使管道前段失败可反映到整体状态。trap 中删除路径前要确保变量来自可信的 `mktemp -d`，不应把该模式机械套到用户传入的任意目录。

### 14.5 可复用的日志处理脚本

假设 `app.log` 中存在 INFO、WARN、ERROR 文本。脚本统计含 ERROR 的行数，并把匹配结果输出给调用者。

```bash
#!/usr/bin/env bash
set -u
log=${1:-app.log}
if [[ ! -r $log ]]; then
    printf 'Unreadable log: %s\n' "$log" >&2
    exit 1
fi
awk '/ERROR/ {print; count++} END {printf "Total: %d\n", count > "/dev/stderr"}' "$log"
```

用 `bash analyze.sh app.log > errors.txt` 执行时，匹配内容进入 errors.txt，统计结果仍显示于终端。此处按“包含 ERROR 的行”统计，并非严格识别 JSON 日志级别字段；结构化日志应使用 jq 等解析器。

---

## 15. 定时任务与计划执行

### 15.1 cron

```bash
crontab -l
crontab -e
```

用户 crontab 的前五个字段依次为分钟（0—59）、小时（0—23）、日（1—31）、月（1—12）、星期（通常 0/7 为周日，1—6 为周一至周六）。其后为命令。系统级 `/etc/crontab` 等可能多出用户名字段。

| 表达式 | 常见含义 |
|---|---|
| `0 2 * * *` | 每天 02:00 |
| `*/15 * * * *` | 每小时的 0、15、30、45 分钟 |
| `0 9 * * 1-5` | 工作日 09:00 |
| `30 18 1 * *` | 每月 1 日 18:30 |
| `@reboot` | cron 服务启动时（常见扩展，依实现） |

```cron
0 2 * * * /home/alice/scripts/backup.sh >> /home/alice/backup.log 2>&1
```

脚本需要有执行权限并正确指定解释器。cron 环境通常比交互 Shell 简单，不应依赖 `.bashrc` 中的 alias 或 PATH；使用绝对路径、明确环境和日志。部分 cron 实现中，日和星期字段都受限时，两者是或关系，不是与。命令中未经转义的 `%` 在常见 cron 实现中具有特殊意义。

不要误用 `crontab -r`：它会删除当前用户的整个 crontab。

### 15.2 systemd timer

```bash
systemctl list-timers --all
systemd-analyze calendar 'daily'
```

以下示例为普通用户的 systemd 定时任务。先准备 `~/.config/systemd/user/backup.service`：

```ini
[Unit]
Description=Run backup script

[Service]
Type=oneshot
ExecStart=%h/scripts/backup.sh
```

再准备 `~/.config/systemd/user/backup.timer`：

```ini
[Unit]
Description=Daily backup timer

[Timer]
OnCalendar=*-*-* 02:00:00
Persistent=true

[Install]
WantedBy=timers.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now backup.timer
systemctl --user list-timers
journalctl --user -u backup.service
```

用户服务需要对应的用户管理器运行。若希望退出登录后仍持续运行，可能需要管理员评估并设置 lingering。`Persistent=true` 可对支持的日历定时器补偿某些停机期间错过的触发，但不是逐次补跑所有遗漏任务的保证。

---

## 16. 软件开发：C/C++、Python、Node.js 与 Git

### 16.1 C/C++ 开发工具链

```bash
sudo apt update
sudo apt install build-essential gdb cmake ninja-build pkg-config git
cc --version
c++ --version
gcc --version
g++ --version
gdb --version
cmake --version
make --version
```

`build-essential` 是 Debian/Ubuntu 常用的基础编译工具元包。GCC 的 `gcc` 通常用于 C，`g++` 用于 C++，后者默认链接 C++ 标准库。`-std=` 用于指定语言标准，`-g` 包含调试信息，`-Wall -Wextra` 启用常见警告。

新建 `main.cpp`：

```cpp
#include <iostream>

int main()
{
    int x = 3;
    int y = 4;
    std::cout << x + y << '\n';
    return 0;
}
```

```bash
g++ -std=c++17 -Wall -Wextra -g -O0 main.cpp -o demo
./demo
```

命令依次指定标准、警告、调试选项、源文件和输出文件。编译成功后 `./demo` 输出 7。文件名 `demo` 无需 `.exe` 后缀。

### 16.2 分步编译与链接

```bash
g++ -E main.cpp -o main.ii    # 预处理
g++ -S main.cpp -o main.s     # 生成汇编代码
g++ -c main.cpp -o main.o     # 编译、汇编为目标文件，不链接
g++ main.o -o demo            # 链接生成可执行文件
```

多文件工程（假设存在 main.cpp 和 calc.cpp，calc.h 是头文件）：

```bash
g++ -std=c++17 -g -c main.cpp -o main.o
g++ -std=c++17 -g -c calc.cpp -o calc.o
g++ main.o calc.o -o demo
```

头文件通常由 `#include` 引入，不作为独立源文件参与普通编译链接。遇到 `undefined reference` 时，检查函数定义是否存在、声明和定义是否一致、目标文件或库是否参与链接。`fatal error: xxx.h: No such file or directory` 通常属于头文件路径或开发包问题。

### 16.3 Make 与 CMake

最小 Makefile（命令行前必须是真正的 Tab，而不是普通空格）：

```makefile
CXX = g++
CXXFLAGS = -std=c++17 -Wall -Wextra -g

.PHONY: all clean
all: demo

demo: main.o calc.o
	$(CXX) main.o calc.o -o demo

main.o: main.cpp calc.h
	$(CXX) $(CXXFLAGS) -c main.cpp -o main.o

calc.o: calc.cpp calc.h
	$(CXX) $(CXXFLAGS) -c calc.cpp -o calc.o

clean:
	rm -f main.o calc.o demo
```

```bash
make
make -j "$(nproc)"      # 并行任务数，内存不足时适当减少
make -n                 # 预览大多数配方，不是对任意 Makefile 的安全沙箱
make clean              # 仅在确认 clean 目标具体行为后使用
```

CMake 常见项目的 `CMakeLists.txt`：

```cmake
cmake_minimum_required(VERSION 3.16)
project(Demo LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
add_executable(demo main.cpp calc.cpp)
```

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build --parallel
ctest --test-dir build --output-on-failure    # 项目定义了测试时使用
./build/demo                                 # 单配置生成器常见路径
```

`-S` 指定源目录，`-B` 指定构建目录。CMake 配置和实际编译是两个步骤。多配置生成器的构建类型和可执行文件路径不同。切换编译器或生成器时，使用新的构建目录可避免旧缓存冲突。

### 16.4 GDB 调试

```bash
gdb ./demo
gdb --args ./demo arg1 arg2
```

以下是 GDB 内部命令，不是 Bash 命令：

| 命令 | 作用 |
|---|---|
| `break main` | 在 main 设置断点 |
| `break main.cpp:10` | 在指定源文件行设置断点 |
| `run` / `r` | 运行被调试程序 |
| `next` / `n` | 下一源代码行，不主动进入普通函数调用 |
| `step` / `s` | 单步进入函数 |
| `continue` / `c` | 继续运行至断点等事件 |
| `finish` | 运行至当前栈帧返回 |
| `print x` / `p x` | 查看表达式的值 |
| `display x` | 停止时自动显示表达式 |
| `info locals` | 当前栈帧局部变量 |
| `info args` | 当前栈帧参数 |
| `info breakpoints` | 查看断点 |
| `delete 1` | 删除编号 1 的断点 |
| `backtrace` / `bt` | 查看调用栈 |
| `frame 1` | 切换至编号 1 的栈帧 |
| `up` / `down` | 向调用者/被调用者方向切换栈帧 |
| `info registers` | 查看寄存器 |
| `disassemble main` | 反汇编 main |
| `x/16xb 地址` | 从地址查看 16 个十六进制字节 |
| `x/8i $pc` | 查看程序计数器处的 8 条指令 |
| `stepi` / `nexti` | 指令级单步 |
| `set disassembly-flavor intel` | x86 调试中选择 Intel 汇编语法 |
| `quit` | 退出调试器 |

例如运行 `break main`、`run`、`next` 后使用 `print x`；若 x 尚未初始化或已经离开作用域，不能把输出当有效值。优化编译可能消除变量或改变指令顺序，因此教学调试通常用 `-g -O0`。断点与源代码行可能并非严格一对一。

出现段错误时，先用 `bt` 查看调用链，然后用 `frame`、`info locals` 追查变量、指针和数组下标，不要仅看崩溃发生的最后一行。

### 16.5 二进制、共享库和运行时排错

```bash
file ./demo
readelf -h ./demo            # ELF 文件头
readelf -d ./demo            # 动态段与依赖等
nm -C ./demo | less          # 符号列表（C++ 名字解码）
objdump -d -M intel ./demo | less   # x86 指令反汇编
ldd ./demo                   # 仅用于可信本地程序，查询动态依赖
```

Linux 可执行文件通常是 ELF 格式。不要对来源不明的可执行文件使用 ldd；可先用 readelf 或 objdump 静态查看依赖声明。`LD_LIBRARY_PATH` 会影响动态加载器搜索，在安全执行模式下可能被忽略，不应作为所有库问题的永久解决方案。

```bash
strace -o trace.log -f ./demo         # 记录系统调用（需 strace）
strace -e trace=openat,read,write ./demo
```

strace 可帮助定位文件不存在、权限拒绝、系统调用错误等；运行过程可能影响时序并输出敏感数据。仅调试有授权的程序。

可使用 AddressSanitizer/UndefinedBehaviorSanitizer 检测部分内存错误和未定义行为：

```bash
g++ -std=c++17 -g -O1 -fsanitize=address,undefined -fno-omit-frame-pointer main.cpp -o demo_san
./demo_san
```

检测工具不能证明程序完全正确；它们只能对运行中经过的路径及支持的错误类型进行检查。Valgrind（可选）也是常用工具：`valgrind --leak-check=full ./demo`，通常需要独立的未启用 ASan 的构建。

### 16.6 Python 虚拟环境

```bash
sudo apt install python3 python3-venv python3-pip
python3 --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install requests
python -m pip list
python -m pip freeze > requirements.txt
# 在另一环境中安装依赖
python -m pip install -r requirements.txt
deactivate
```

`.venv` 将项目包与系统 Python 隔离。Ubuntu 等系统可能通过 PEP 668 保护系统 Python，出现 externally-managed-environment 时应优先使用 venv 或 pipx，不要默认用 `sudo pip install` 或强行破坏系统环境。

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

此命令临时提供当前目录的 HTTP 访问，默认示例绑定本地回环地址。它不适合生产服务，也不要在含敏感文件的目录中无意公开内容。

### 16.7 Node.js、Java 与其他运行环境

```bash
node --version
npm --version
npm ci                       # 已存在兼容的 package-lock.json 时，按锁文件安装
npm run                       # 查看脚本
npm run build                 # 项目已定义 build 时
java -version
javac -version
```

发行版仓库的 Node.js 版本可能不满足项目要求，应按项目的版本约束选择受信任的安装途径。`npm ci` 会替换已有 node_modules，并要求锁文件与项目声明匹配；不要用 `sudo npm install` 掩盖普通项目目录的权限问题。Java 应区分 JDK（开发）和 JRE（运行环境）。

### 16.8 Git 基础衔接

详细命令请见独立的《Git 与 GitHub 操作手册》。Linux 中最常用的操作如下：

```bash
git --version
git status -sb
git diff
git log --oneline -n 10
git branch -vv
git remote -v
git fetch
```

Linux 文件名通常区分大小写，与某些 Windows/macOS 文件系统不同。跨平台项目应避免仅大小写不同的文件名。使用 `.gitignore` 排除构建目录、虚拟环境和密钥；已经被 Git 跟踪的文件不会因新增 ignore 规则而自动停止跟踪。

---

## 17. 虚拟机、Ubuntu 桌面与 WSL

### 17.1 VMware 虚拟机环境

在 Ubuntu 虚拟机中使用开源 VMware guest tools：

```bash
sudo apt update
sudo apt install open-vm-tools
# Ubuntu 桌面需要图形集成时可选装：
sudo apt install open-vm-tools-desktop
systemctl status open-vm-tools
vmware-hgfsclient
```

服务名可能因安装版本不同而变化，可 `systemctl list-unit-files | grep -i vm` 查找。主客机共享目录必须先在 VMware 主机端的虚拟机设置中启用。`vmware-hgfsclient` 列出共享名称，不等于已经成功挂载。

假设 VMware 中配置了共享名 `Vmware_Share`：

```bash
sudo mkdir -p /mnt/hgfs
sudo vmhgfs-fuse .host:/Vmware_Share /mnt/hgfs -o allow_other
findmnt /mnt/hgfs
ls -la /mnt/hgfs
```

`allow_other` 允许其他本地用户访问该 FUSE 挂载，是否能使用还取决于运行身份和 FUSE 配置。仅在确实需要共享访问时设置；私人目录应选择更严格的挂载权限。挂载根目录 `.host:/` 时，挂载点内通常可看到各共享名子目录；指定 `.host:/Vmware_Share` 时，挂载点直接对应该共享的内容。

卸载前先关闭使用共享目录的程序：`sudo umount /mnt/hgfs`；特定 FUSE 环境也可用适用版本的 `fusermount3 -u`。共享文件夹的权限、文件通知、符号链接和性能可能与原生 ext4 不同。编译或 Git 工作树若出现异常，可先复制到虚拟机本地目录测试。

### 17.2 图形桌面与显示环境

```bash
printf '%s\n' "$XDG_SESSION_TYPE"   # 常见为 wayland 或 x11
printf '%s\n' "$XDG_CURRENT_DESKTOP"
xdg-open .                          # 在有桌面会话时打开目录
xdg-open report.pdf                 # 调用默认应用
loginctl list-sessions
```

X11 环境常见 `xrandr`；Wayland 下它可能无法报告全部真实显示设置，不能照搬 X11 操作。桌面剪贴板工具如 xclip/xsel 面向 X11，wl-copy/wl-paste 面向 Wayland（需安装 wl-clipboard，且依桌面环境支持）。

```bash
printf 'hello' | wl-copy   # Wayland 会话中
wl-paste
```

远程无图形会话、纯服务器或容器不一定提供图形剪贴板和桌面打开功能。

### 17.3 WSL 与 Windows 主机命令的边界

以下命令在 Windows PowerShell 或 CMD 中执行，而非普通 Linux Shell：

```powershell
wsl --list --verbose
wsl --status
wsl --shutdown
```

`wsl --shutdown` 会停止正在运行的 WSL 发行版及其相关环境，应先保存数据。WSL 常可通过 `/mnt/c` 访问 Windows C 盘，但配置可变。Linux 项目通常放在 WSL 自身文件系统（如 `~/projects`）中更合适，尤其是大量小文件的编译和 Git 操作。现代 WSL 可以在支持版本和配置下运行 systemd；不能假定所有 WSL 环境都有完整的服务管理或硬件访问。

---

## 18. 容器与基础部署

### 18.1 Docker 核心概念与查询

镜像是容器的文件系统及运行配置模板，容器是由镜像启动的实例。容器共享宿主内核，不等同于完整虚拟机。以下命令假设已通过官方或发行版可信方式安装 Docker Engine，并且当前用户拥有相应权限。

```bash
docker version
docker info
docker image ls
docker ps
docker ps -a
docker volume ls
docker network ls
docker system df
```

Docker 守护进程访问权限通常具有很高的宿主机控制能力。加入 docker 组并不只是普通文件读取权限，应谨慎授予；rootless 模式有不同的配置和限制。

### 18.2 启动、查看和清理容器

```bash
docker run --rm hello-world
docker run -d --name demo-web -p 127.0.0.1:8080:80 nginx:stable
docker logs --tail 50 demo-web
docker inspect demo-web
docker exec -it demo-web sh
curl -I http://127.0.0.1:8080
docker stop demo-web
docker rm demo-web
```

`-d` 后台运行，`--name` 设置名称，`-p` 的示例仅绑定宿主回环地址并把宿主 8080 转发至容器 80 端口；`--rm` 在容器退出后删除该容器。镜像标签可以随发布更新而改变，生产环境应按需求固定版本甚至摘要。

默认情况下删除容器与删除镜像、命名数据卷是不同操作。重要数据应保存到明确管理的卷或备份路径。`docker system prune`、`docker volume prune`、`docker compose down -v` 都可能删除资源或数据，必须先确认范围。

### 18.3 Docker Compose

```yaml
services:
  web:
    image: nginx:stable
    ports:
      - "127.0.0.1:8080:80"
```

保存为 `compose.yaml`，在其所在目录运行：

```bash
docker compose config
docker compose up -d
docker compose ps
docker compose logs --tail 50
docker compose down
```

新式 Compose 插件通常用 `docker compose`，旧版可能是独立的 `docker-compose` 命令。`config` 输出可能包含解析后的敏感变量，分享前应检查。

### 18.4 Nginx 基础服务排查

```bash
sudo nginx -t
systemctl status nginx
sudo journalctl -u nginx -n 50
sudo ss -lntp 'sport = :80'
curl -I http://127.0.0.1
```

Ubuntu 上 Nginx 配置常位于 `/etc/nginx/nginx.conf`、`/etc/nginx/sites-available/`、`sites-enabled/` 等；其他安装方式可能仅使用 conf.d。配置变更后，先 `sudo nginx -t` 检查，再在确认无误后 `sudo systemctl reload nginx`。若公网访问失败，应区分 Nginx 配置、监听端口、防火墙、云安全组和 DNS，而非直接关闭全部安全控制。

---

## 19. 常见故障：按现象选择命令

### 19.1 Command not found

```bash
command -v program
type -a program
printf '%s\n' "$PATH" | tr ':' '\n'
apt search program
```

先判断命令拼写、包是否安装、可执行名称是否与包名不同、PATH 是否正确。当前目录中的可执行文件应使用 `./program`。例如 Debian 的 fd-find 可执行文件常叫 fdfind。

### 19.2 Permission denied

```bash
id
ls -ld /path/to/parent
ls -l /path/to/file
namei -l /path/to/file
getfacl /path/to/file
findmnt -T /path/to/file
```

按顺序确认用户身份、目录逐层 x 权限、文件本身的权限、ACL 和挂载选项。如果是脚本，检查执行位、shebang 解释器路径、文件换行符和文件系统 `noexec`。不是所有 Permission denied 都应通过 sudo 解决。

### 19.3 文件存在，但执行时提示 No such file or directory

```bash
ls -l ./program
file ./program
head -n 1 script.sh
readelf -l ./program | grep -i interpreter
```

脚本可能引用不存在的解释器，也可能含 Windows CRLF，使 shebang 被解析为错误路径。ELF 程序可能依赖不存在的动态解释器。不要只检查程序文件是否存在。

```bash
file script.sh
sed -n '1,3l' script.sh
# 确认文件确实需要转换，保留原文件副本后：
sed -i.bak 's/\r$//' script.sh
```

### 19.4 Address already in use

```bash
sudo ss -lntp 'sport = :8080'
sudo lsof -nP -iTCP:8080 -sTCP:LISTEN
ps -p 1234 -o pid,user,args
```

把 1234 换为实际查到的 PID。检查端口是否被自己之前启动的程序、容器或正式服务占用。若属于系统服务，用 systemctl 正常管理；若是自己的临时进程，可正常停止或使用其他空闲端口。不要直接强制杀死未知进程。

### 19.5 磁盘满或无法写入

```bash
df -hT
df -ih
findmnt -T /path/to/target
sudo du -xhd1 /var | sort -h
sudo lsof +L1
sudo journalctl --disk-usage
```

先分辨容量、inode、只读挂载或配额问题，再找占用来源。大量日志通常意味着程序异常，清理日志之外还应解决错误根因。已删除文件被进程持有时，应通过正常关闭或重启该进程释放，而非任意写入 `/proc/PID/fd/`。

### 19.6 网络、软件源和 SSH 无法连接

```bash
ip -br addr
ip route
ip route get 1.1.1.1
ping -c 3 1.1.1.1
getent ahosts example.com
curl -v --connect-timeout 5 https://example.com
ssh -v user@server.example.com
```

- 没有 IP：检查网卡、虚拟机 NAT/桥接配置及 DHCP。
- 有 IP 但无合适路由：检查默认网关和路由策略。
- IP 可达而域名不可解析：检查 DNS 和系统解析器。
- 只有某个端口连接失败：检查服务监听地址、防火墙及远端路由。
- TLS 失败：检查证书、域名、系统时间与代理配置。

虚拟机 NAT 和桥接的可达性不同。主机能上网并不保证客体配置正常。代理设置也可能仅作用于某一程序，不是系统级全局开关。

### 19.7 内存不足、程序卡死和异常退出

```bash
free -h
uptime
top
vmstat 1 5
sudo journalctl -k -b | grep -Ei 'oom|out of memory|killed process'
```

若出现 OOM，应先找真正使用内存的进程及 cgroup 限制，评估工作负载、内存泄漏和并发数量。不要简单清空缓存或无条件增加 swap 掩盖问题。

```bash
coredumpctl list              # 仅在支持并保留 core dump 的系统
coredumpctl info              # 查看最近可用条目
```

Core dump 可能包含敏感数据，是否生成取决于 ulimit、系统配置和服务策略。出现崩溃时可先对自己的程序使用 GDB 或 sanitizer 复现问题。

### 19.8 启动和挂载异常

```bash
systemctl --failed
sudo journalctl -b -p err
lsblk -f
findmnt --verify --verbose
sudo journalctl -k -b | tail -n 100
```

先区分服务失败、文件系统错误、设备缺失、fstab 配置错误和驱动问题。不要因启动失败就盲目重装或格式化；优先保留原数据并获取错误日志。

---

## 20. 综合速查与常用工具安装索引

### 20.1 高频命令按用途速查

| 目标 | 优先命令 |
|---|---|
| 查看自己在哪 | `pwd` |
| 浏览目录、隐藏文件 | `ls -lah` |
| 查找文件 | `find`、`locate` |
| 搜索内容 | `grep`、`rg` |
| 看大日志 | `less`、`tail -F` |
| 查看文件实际类型 | `file` |
| 比较修改 | `diff -u`、`git diff` |
| 看权限和身份 | `ls -l`、`id`、`namei -l` |
| 修改权限 | `chmod`、`chown`（先确定范围） |
| 查看进程 | `ps`、`top`、`pgrep` |
| 查看内存/负载 | `free -h`、`uptime`、`vmstat` |
| 查看磁盘/挂载 | `df -hT`、`lsblk -f`、`findmnt` |
| 定位目录占用 | `du -h --max-depth=1`、`ncdu` |
| 看服务 | `systemctl status` |
| 看日志 | `journalctl -u`、`journalctl -k` |
| 看本机网络 | `ip -br addr`、`ip route` |
| 查端口 | `ss -lntup`、`lsof -i` |
| 查 DNS | `getent ahosts`、`dig` |
| 测试 HTTP | `curl -I`、`curl -v` |
| 远程登录 | `ssh` |
| 远程复制/同步 | `scp`、`rsync` |
| 压缩与解压 | `tar`、`zip`、`unzip` |
| 查询或安装软件 | `apt policy`、`apt install` |
| 编译和调试 | `g++`、`cmake`、`gdb` |
| 检查脚本语法 | `bash -n`、`shellcheck` |

### 20.2 Ubuntu/Debian 可选工具的包名

以下为常见对应关系，不要求全部安装；具体软件源、架构和版本可能影响可用性。先 `apt show 包名`，再根据需求安装。

| 软件包 | 常见程序 |
|---|---|
| `coreutils` | ls、cp、mv、sort、wc、sha256sum 等 |
| `findutils` | find、xargs |
| `grep`、`sed`、`gawk` | grep、sed、gawk（系统 awk 也可能是其他实现） |
| `util-linux` | lsblk、findmnt、flock 等（部分工具可能分包） |
| `procps` | ps、top、free、vmstat、sysctl |
| `iproute2` | ip、ss、tc 等 |
| `iputils-ping` | ping |
| `dnsutils` | dig、nslookup 等（可能是依赖元包） |
| `traceroute` | traceroute |
| `curl`、`wget` | 网络请求和下载 |
| `openssh-client`、`openssh-server` | SSH 客户端/服务器 |
| `rsync` | 文件同步 |
| `lsof`、`psmisc` | lsof、fuser、pstree 等 |
| `htop`、`sysstat` | 资源监控 |
| `tree`、`ncdu` | 目录与占用分析 |
| `ripgrep`、`fd-find`、`plocate` | 文本、文件名与索引搜索 |
| `jq` | JSON 查询、转换 |
| `file`、`unzip`、`zip` | 文件类型与 ZIP |
| `acl` | getfacl、setfacl |
| `tmux` | 终端会话管理 |
| `pciutils`、`usbutils` | lspci、lsusb |
| `smartmontools` | smartctl 等磁盘健康工具 |
| `build-essential`、`gdb`、`cmake` | C/C++ 工具链 |
| `binutils`、`strace`、`valgrind` | 二进制分析、运行时排查 |
| `python3-venv`、`pipx` | Python 环境与隔离 CLI 安装 |
| `shellcheck` | Shell 脚本静态检查 |
| `open-vm-tools` | VMware guest tools |

### 20.3 其他高价值工具及用法

```bash
jq '.' data.json                     # 格式化 JSON
jq -r '.name' data.json               # 读取 name 字段，字符串以原始文本输出
jq -r '.items[] | .id' data.json      # 假设 items 是包含对象的数组
curl -fLsS https://api.example.com/items | jq '.'
```

最后一条使用示例 API 地址，并不保证存在；真实使用时可开启 Bash pipefail，避免 curl 失败但后面的 jq 退出状态掩盖错误。

```bash
watch -n 2 'df -h'                 # 每两秒重复显示
xargs -0 -r printf '%s\n'          # 从 NUL 分隔输入构造参数（GNU）
seq 1 5                           # 输出 1 至 5
shuf -n 3 names.txt                # 随机选取最多三行
factor 360                        # 整数因数分解
printf 'scale=4; 22/7\n' | bc      # bc 可选安装；小数运算
```

### 20.4 Linux 与 macOS 常见差异

| 场景 | Linux（GNU 工具链常见） | macOS（BSD/Darwin 常见） |
|---|---|---|
| 系统版本 | `cat /etc/os-release` | `sw_vers` |
| 包管理 | apt/dnf/pacman | Homebrew（需安装） |
| 服务 | systemctl（systemd 系统） | launchctl |
| 端口查询 | `ss -lntp` | `lsof -iTCP -sTCP:LISTEN` |
| 网卡与路由 | `ip addr`、`ip route` | `ifconfig`、`route` |
| 磁盘 | `lsblk`、`findmnt` | `diskutil list` |
| 内存 | `free -h` | `vm_stat` |
| 系统日志 | journalctl 等 | `log show` 等 |
| 打开桌面文件 | `xdg-open`（桌面会话） | `open` |
| sed 原地编辑 | `sed -i.bak ...` | `sed -i .bak ...`（BSD 形式） |
| 文件大小字段 | `stat -c '%s' file` | `stat -f '%z' file` |
| SHA-256 | `sha256sum file` | `shasum -a 256 file` |
| date 解析日期 | GNU `date -d` | BSD `date -j -f` 等 |

脚本需要跨平台时，尽量使用 POSIX 共有选项，或明确依赖 GNU 工具。不要因为两个系统都支持同名命令就假定参数和输出格式完全一样。

---

## 附录：进一步查阅与版本验证

本手册是为实际使用组织的命令参考，不是某一发行版所有软件的完整 API 文档。命令与示例默认适用于常见 GNU/Linux 环境；对于系统级管理、服务配置以及可选工具，以本机 `--help`、`man` 和目标版本官方手册为准。

- GNU Coreutils 官方手册：https://www.gnu.org/software/coreutils/manual/coreutils.html
- GNU Bash Reference Manual：https://www.gnu.org/software/bash/manual/html_node/index.html
- GNU Findutils：https://www.gnu.org/software/findutils/manual/html_mono/find.html
- Linux man-pages：https://man7.org/linux/man-pages/
- Ubuntu Server 官方文档：https://ubuntu.com/server/docs/
- Ubuntu 网络配置：https://ubuntu.com/server/docs/how-to/networking/
- Ubuntu 防火墙：https://ubuntu.com/server/docs/how-to/security/firewalls/
- systemctl 官方文档：https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
- journalctl 手册：https://man7.org/linux/man-pages/man1/journalctl.1.html
- Debian APT 文档：https://manpages.debian.org/apt
- Fedora 文档：https://docs.fedoraproject.org/
- ArchWiki：https://wiki.archlinux.org/
- OpenSSH 手册：https://www.openssh.com/manual.html
- Git 官方文档：https://git-scm.com/docs
- CMake 官方文档：https://cmake.org/cmake/help/latest/
- GDB 官方文档：https://sourceware.org/gdb/current/onlinedocs/gdb.html/
- Python venv 官方文档：https://docs.python.org/3/library/venv.html
- Docker 官方文档：https://docs.docker.com/
- WSL 官方文档：https://learn.microsoft.com/windows/wsl/

> [!summary] 学习建议
> 首先熟悉文件、路径、文本、管道、权限与包管理。然后结合实际问题练习 `ps`、`ss`、`df`、`journalctl` 和 `systemctl`。需要写脚本时再学习 Bash 条件、循环、引用与退出状态。系统配置和危险命令应在可恢复的虚拟机或备份环境练习，养成先查询、再预演、最后修改的习惯。

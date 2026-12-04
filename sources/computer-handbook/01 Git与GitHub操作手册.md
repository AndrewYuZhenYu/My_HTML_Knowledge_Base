# Git、GitHub 与 VS Code 实用手册

> [!note] 使用范围
> 合并原包的 Git 零基础教程及两份命令手册。前六节用于学习完整工作流，后面按功能提供进阶命令索引。示例中的用户名、URL、分支及尖括号占位符必须按实际值替换，不要原样输入尖括号。命令默认在 Git Bash、macOS zsh 或兼容 Shell 中使用；简单 Git 命令也可在 CMD/PowerShell 执行，环境变量和管道语法则有差异。

## 1. 先理解 Git 在管理什么

Git 是本地版本控制系统；GitHub 是远程托管平台；VS Code 是编辑器。三个工具各司其职，Git 不会因为你保存了一个文件就自动把它上传。

```text
工作区（实际文件） ──add──> 暂存区（准备提交的快照）
                         ──commit──> 本地仓库（历史）
                                     ──push──> 远程仓库
远程仓库 ──fetch──> 本地远程跟踪分支 ──merge/rebase──> 本地分支
```

`HEAD` 通常指向当前分支的最新提交，分支本质上是指向提交的引用。`origin` 只是默认远程名称，并不是 GitHub 的同义词。`origin/main` 是本地记录的远端分支位置，只有获取远端更新后才会刷新。

| 操作 | 修改本地文件 | 创建提交 | 与远程联网 |
|---|---|---|---|
| 保存编辑器文件 | 是 | 否 | 否 |
| `git add` | 否 | 否 | 否 |
| `git commit` | 通常否 | 是 | 否 |
| `git fetch` | 否 | 否 | 是 |
| `git pull` | 可能 | 可能 | 是 |
| `git push` | 否 | 否 | 是 |

## 2. 安装、身份和认证

Windows 从 [Git 官网](https://git-scm.com/downloads) 获取安装程序；安装时选择可在命令行和第三方软件使用 Git 的 PATH 选项。Git Bash 适合执行 Unix 风格命令。VS Code 可以设为默认提交编辑器。安装选项随版本变化，无须机械照搬旧截图。

macOS 可以使用 `xcode-select --install` 安装命令行工具，或通过已安装的 Homebrew 使用 `brew install git`。Linux 使用本发行版包管理器。

```bash
git --version
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"
git config --global init.defaultBranch main
git config --list --show-origin
```

姓名和邮箱是提交元数据，不等于 GitHub 登录。若不希望公开真实邮箱，可在 GitHub 邮箱设置中查看自己的 noreply 地址。工作项目可在该仓库内设置局部身份（不加 `--global`）。

### HTTPS 与 SSH

HTTPS 访问 GitHub 可通过 Git Credential Manager、浏览器授权或合适权限的个人访问令牌认证，不应把账户密码、令牌写进仓库地址或源代码。SSH 是另一种方式：

```bash
ssh-keygen -t ed25519 -C "your.email@example.com"
```

按提示选择密钥位置（不要覆盖已有密钥）；将公钥文件（通常 `~/.ssh/id_ed25519.pub`）内容添加到 GitHub 的 SSH keys 设置。私钥不能上传或分享。测试：

```bash
ssh -T git@github.com
```

首次连接应通过官方文档核对主机指纹；成功认证的提示可能仍说明 GitHub 不提供 Shell 访问，这不是失败。

## 3. 第一次建立项目：二选一

### 3.1 远端已存在：Clone

先在 GitHub 新建仓库，若选择初始化 README，远端就已有一个提交。将仓库 HTTPS/SSH 地址复制下来，在项目父目录运行：

```bash
git clone https://github.com/OWNER/REPO.git
cd REPO
git status
code .
```

`code .` 需要 VS Code 命令行入口已配置，否则用编辑器的“打开文件夹”。不要每次修改都重新 clone；已有本地项目以后使用 fetch/pull。

### 3.2 本地已有代码：Init

先确认当前目录就是项目根目录，准备 `.gitignore`，再建立本地仓库。远端新建空仓库时不初始化 README、许可证等，避免两个独立根提交。

```bash
git init -b main
git add .
git status
git commit -m "Initial commit"
git remote add origin https://github.com/OWNER/REPO.git
git push -u origin main
```

如果已经有 `origin`，先 `git remote -v`，需要改地址时使用 `git remote set-url origin ...`。不要再添加重复远端。

## 4. 每日工作流：从修改到上传

在项目根目录操作，先确认当前分支及工作区状态。

```bash
git status
git pull --ff-only
# 编辑、保存并测试文件
git diff
git add README.md
git diff --cached
git commit -m "docs: update usage guide"
git push
```

`--ff-only` 要求本地分支可直接快进；若历史分叉会拒绝，而不是擅自合并。此时先 `git fetch`，观察 `git log --oneline --graph --all`，再决定合并还是变基。

### VS Code 对照

|界面操作|对应含义|
|---|---|
|Source Control（源代码管理）|查看改动与分支状态|
|文件旁的 `+`|暂存此文件，类似 `git add`|
|暂存文件旁的 `-`|取消暂存，保留工作区修改|
|提交按钮|建立本地 commit|
|Push / Pull|上传提交 / 获取并整合更新|
|Sync Changes|通常涉及拉取与推送；先检查冲突和分支|

提交前审查差异，避免不小心暂存配置、构建缓存或密码。提交说明尽量表达变更的目的：`fix: correct login timeout`、`feat: add export function`、`docs: clarify setup`。

### 状态短码

`git status -sb` 显示分支及简短文件状态。两列状态分别对应暂存区相对 HEAD、工作区相对暂存区。` M` 是未暂存修改，`M ` 是已暂存修改，`MM` 是暂存之后又有修改，`??` 是未跟踪文件，`UU` 是未解决冲突。

## 5. 分支、冲突和撤销的选择

```bash
git switch -c feature/export
# 修改并提交后
git switch main
git merge feature/export
git branch -d feature/export
```

合并冲突时先 `git status`，在冲突文件中找到 `<<<<<<<`、`=======`、`>>>>>>>` 标记，保留合理内容，删除标记，运行测试，然后 `git add 文件名`。普通 merge 用 `git commit` 或 `git merge --continue` 完成；rebase 用 `git rebase --continue` 完成。不能解决时分别使用 `git merge --abort` 或 `git rebase --abort`。不要无条件选择全部 ours 或 theirs（rebase 的含义与普通 merge 不同）。

| 实际需求 | 优先命令 | 影响 |
|---|---|---|
| 取消暂存单个文件 | `git restore --staged -- file.txt` | 保留文件内容 |
| 丢弃未暂存修改 | `git restore -- file.txt` | 从暂存区恢复，可能丢失编辑 |
| 恢复到指定提交的文件 | `git restore --source=HEAD -- file.txt` | 覆盖工作区文件 |
| 修改尚未推送的最后提交 | `git commit --amend` | 新的提交 ID |
| 取消最近提交但保留暂存 | `git reset --soft HEAD~1` | 移动本地分支 |
| 撤销已公开提交 | `git revert <commit>` | 创建反向提交，不重写历史 |
| 找回误移分支的提交 | `git reflog`，确认 SHA 后建恢复分支 | 仅限仍保留的对象 |

> [!danger] 不可把清理当作万能修复
> `reset --hard` 会丢弃已跟踪文件的未提交内容，`clean -fd` 删除未跟踪文件与目录；先 `git status`、`git diff`，必要时备份并运行 `git clean -nd` 预览。`--force-with-lease` 比无条件强推多一层检查，不是无风险操作。公共分支的历史应尽量不重写。

## 6. 忽略文件、大文件、故障处理

项目根目录的 `.gitignore` 可以写入：

```gitignore
build/
node_modules/
.venv/
.env
*.log
.DS_Store
```

已被跟踪的文件不会因加入忽略规则而自动取消追踪；使用 `git rm --cached -- file` 后提交。文件仍留在本机。忽略规则也不能清除历史中的秘密。

- 处理泄露的凭据：先在服务端吊销或轮换，然后按 [GitHub 清除敏感数据文档](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository) 协调历史改写（通常使用 git-filter-repo），提醒协作者重新同步。不要把真实秘密放进 `git log -S` 等终端命令。
- 大二进制文件：GitHub 普通 Git 单文件上限为 100 MiB；超过 50 MiB 会有警告。需要保留大型文件版本时考虑 Git LFS，先安装 LFS，再执行 `git lfs install`、`git lfs track "*.zip"`，提交 `.gitattributes` 与文件。已进入旧历史的大文件不会自动迁移；先备份再评估 `git lfs migrate` 的改写范围。
- 跨平台换行：建议用项目 `.gitattributes` 明确 `* text=auto`，必要时对脚本设 `eol=lf`。不要为了一个换行问题随意更改全局配置。

| 报错或现象 | 检查与解决 |
|---|---|
| `git is not recognized` | 重开终端，检查 PATH 和 `where git`（CMD）/`command -v git`（zsh） |
| `not a git repository` | 确认进入项目根目录；不要随意在错误目录 init |
| `nothing to commit` | 查看 `git status`，确认是否已保存或被忽略 |
| `Everything up-to-date` | 检查是否 commit、当前分支、远端和推送目标 |
| `non-fast-forward` | fetch 后检查分叉；正常 merge/rebase，不盲目 force |
| `Authentication failed` | 检查账户、凭据管理器、令牌范围或 SSH 配置 |
| `src refspec main does not match any` | 确认至少有一个提交及当前分支名称 |
| `remote origin already exists` | `git remote -v` 后必要时 set-url |
| detached HEAD | 若需保留当前提交，`git switch -c rescue-work` |

以下进入分功能命令索引。不要把一个代码块中的所有命令连续粘贴执行：同一块内通常列出的是不同场景下的备选命令。

## 7. 配置与初始化

### 配置命令

```bash
# 设置全局用户名和邮箱
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 设置当前仓库的用户名和邮箱
git config user.name "Your Name"
git config user.email "your.email@example.com"

# 查看所有配置
git config --list

# 查看全局配置
git config --global --list

# 设置默认编辑器
git config --global core.editor "code --wait"

# 设置别名
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.st status
git config --global alias.lg "log --oneline --graph"

# 设置颜色输出
git config --global color.ui auto

# 设置行尾处理（Windows）
git config --global core.autocrlf true

# 设置行尾处理（Mac/Linux）
git config --global core.autocrlf input

# 查看特定配置项
git config user.name
```

### 初始化仓库

```bash
# 初始化新仓库
git init

# 初始化指定目录的仓库
git init /path/to/repository

# 初始化裸仓库（用于远程仓库）
git init --bare

# 克隆远程仓库
git clone <repository-url>

# 克隆特定分支
git clone -b <branch-name> <repository-url>

# 克隆指定深度（浅克隆）
git clone --depth 1 <repository-url>

# 克隆到指定目录
git clone <repository-url> <directory-name>
```

## 8. 基本操作

### 文件状态

```bash
# 查看状态
git status

# 简短输出状态
git status -s
git status --short

# 不显示未追踪文件（仍显示已跟踪文件的修改）
git status -uno
```

### 添加文件

```bash
# 添加单个文件
git add <filename>

# 添加多个文件
git add file1 file2 file3

# 添加所有文件（包括新文件、修改、删除）
git add -A
git add --all

# 暂存当前目录树中的新增、修改和删除（现代 Git）
git add .

# 添加所有修改和删除（不包括新文件）
git add -u
git add --update

# 交互式添加（按块选择）
git add -i

# 补丁模式添加（逐块确认）
git add -p
```

### 提交

```bash
# 提交并添加消息
git commit -m "commit message"

# 提交所有已追踪的修改（跳过git add）
git commit -a -m "message"

# 修改最后一次提交（消息或内容）
git commit --amend

# 修改最后一次提交的消息
git commit --amend -m "new message"

# 添加文件到最后一次提交
git add forgotten-file
git commit --amend

# 空提交（用于触发CI/CD）
git commit --allow-empty -m "trigger build"
```

## 9. 分支操作

### 创建与切换

```bash
# 列出本地分支
git branch

# 列出所有分支（包括远程）
git branch -a

# 列出远程分支
git branch -r

# 创建新分支
git branch <branch-name>

# 切换分支
git checkout <branch-name>

# 创建并切换分支
git checkout -b <branch-name>

# 从远程分支创建本地分支
git checkout -b <local-branch> origin/<remote-branch>

# 切换回上一个分支
git checkout -

# 使用switch命令（Git 2.23+）
git switch <branch-name>
git switch -c <branch-name>
```

### 合并与变基

```bash
# 合并分支
git merge <branch-name>

# 禁止快进合并，生成合并提交
git merge --no-ff <branch-name>

# 压缩合并（将多个提交压缩成一个）
git merge --squash <branch-name>

# 合并并提交（默认）
git merge --commit <branch-name>

# 变基操作
git rebase <branch-name>

# 交互式变基（整理提交历史）
git rebase -i HEAD~3

# 继续变基（解决冲突后）
git rebase --continue

# 跳过当前提交
git rebase --skip

# 放弃变基
git rebase --abort

# 变基时保留合并提交
git rebase --rebase-merges
```

### 删除分支

```bash
# 删除本地分支
git branch -d <branch-name>

# 强制删除未合并的分支
git branch -D <branch-name>

# 删除远程分支
git push origin --delete <branch-name>
git push origin :<branch-name>

# 清理本地不存在的远程分支引用
git remote prune origin
```

## 10. 远程操作

### 远程仓库管理

```bash
# 查看远程仓库
git remote

# 查看详细信息
git remote -v

# 添加远程仓库
git remote add <name> <url>

# 修改远程仓库地址
git remote set-url <name> <new-url>

# 删除远程仓库
git remote remove <name>

# 重命名远程仓库
git remote rename <old-name> <new-name>

# 显示远程仓库信息
git remote show <name>
```

### 推送与拉取

```bash
# 推送分支
git push origin <branch-name>

# 推送并设置上游
git push -u origin <branch-name>

# 推送所有分支
git push --all origin

# 推送标签
git push --tags

# 删除远程分支
git push origin --delete <branch-name>

# 强制推送（危险）
git push --force origin <branch-name>

# 带租约强推：检查远端引用是否符合预期，仍会改写历史
git push --force-with-lease

# 拉取远程更新
git pull

# 拉取并变基
git pull --rebase

# 仅获取远程更新（不合并）
git fetch

# 获取所有远程仓库的更新
git fetch --all

# 获取特定分支
git fetch origin <branch-name>

# 获取并清理已删除的远程分支引用
git fetch --prune
```

## 11. 查看历史

### 日志查看

```bash
# 查看提交历史
git log

# 单行显示
git log --oneline

# 图形化显示
git log --graph

# 显示最近n条提交
git log -n 10

# 显示每次修改的差异
git log -p

# 显示统计信息
git log --stat

# 指定作者
git log --author="name"

# 指定提交者
git log --committer="name"

# 搜索提交消息
git log --grep="keyword"

# 显示文件修改历史
git log --follow <filename>

# 查看某个文件的修改历史
git log -p <filename>

# 美化输出
git log --pretty=format:"%h - %an, %ar : %s"

# 显示分支图
git log --oneline --graph --all --decorate
```

### 差异对比

```bash
# 查看工作区和暂存区的差异
git diff

# 查看暂存区和最后提交的差异
git diff --staged
git diff --cached

# 查看工作区和最后提交的差异
git diff HEAD

# 查看两个提交的差异
git diff <commit1> <commit2>

# 查看两个分支的差异
git diff <branch1> <branch2>

# 查看单个文件的差异
git diff <filename>

# 显示差异的统计信息
git diff --stat

# 忽略空白字符
git diff -w

# 查看文件的单词级别差异
git diff --word-diff
```

## 12. 撤销与恢复

### 工作区撤销

```bash
# 丢弃工作区的修改
git checkout -- <filename>
git restore <filename>  # Git 2.23+

# 丢弃所有工作区修改
git checkout -- .
git restore .  # Git 2.23+

# 从暂存区移除文件（不删除文件）
git reset HEAD <filename>
git restore --staged <filename>  # Git 2.23+

# 取消暂存所有文件
git reset HEAD
```

### 提交撤销

```bash
# 撤销提交，保留修改
git reset --soft HEAD~1

# 撤销提交，并取消暂存
git reset --mixed HEAD~1

# 彻底撤销提交，删除修改
git reset --hard HEAD~1

# 撤销到指定提交
git reset --hard <commit-hash>

# 撤销合并
git reset --hard ORIG_HEAD

# 撤销指定提交（生成反向提交）
git revert <commit-hash>

# 撤销一个提交范围（不含左端提交；先查看 git log）
git revert <oldest>..<newest>

# 撤销合并提交（-m 1 指定第一个父提交为主线，先核实父提交）
git revert -m 1 <merge-commit-hash>

# 生成撤销改动，但暂不自动提交
git revert -n <commit-hash>
```

### 暂存操作

```bash
# 暂存当前修改
git stash

# 暂存并包含未追踪文件
git stash -u
git stash --include-untracked

# 暂存所有文件（包括被忽略的文件）
git stash -a

# 列出所有暂存
git stash list

# 恢复最近暂存（保留暂存）
git stash apply

# 恢复特定暂存
git stash apply 'stash@{1}'

# 恢复并删除暂存
git stash pop

# 删除最近暂存
git stash drop

# 删除特定暂存
git stash drop 'stash@{1}'

# 清空所有暂存
git stash clear

# 查看暂存内容
git stash show

# 查看暂存内容的详细信息
git stash show -p
```

## 13. 标签管理

### 创建标签

```bash
# 创建轻量标签
git tag <tag-name>

# 创建附注标签（推荐）
git tag -a <tag-name> -m "tag message"

# 为历史提交打标签
git tag -a <tag-name> <commit-hash> -m "message"

# 创建签名标签
git tag -s <tag-name> -m "message"
```

### 查看与删除

```bash
# 列出所有标签
git tag

# 列出匹配模式的标签
git tag -l "v1.*"

# 查看标签详细信息
git show <tag-name>

# 删除本地标签
git tag -d <tag-name>

# 删除远程标签
git push origin --delete <tag-name>
git push origin :refs/tags/<tag-name>

# 推送单个标签
git push origin <tag-name>

# 推送所有标签
git push --tags

# 推送分支及可从所推提交到达的缺失附注标签
git push --follow-tags
```

## 14. 高级操作

### 交互式变基

```bash
# 整理最近3次提交
git rebase -i HEAD~3

# 交互式变基的常用命令：
# pick - 使用该提交
# reword - 使用该提交但修改提交信息
# edit - 使用该提交但停下来修改
# squash - 使用该提交但合并到前一个提交
# fixup - 类似squash但丢弃提交信息
# drop - 删除该提交

# 拆分提交
git rebase -i HEAD~1
# 在编辑器中将要拆分的提交标记为edit
git reset HEAD^
git add file1
git commit -m "part 1"
git add file2
git commit -m "part 2"
git rebase --continue
```

### 二分查找定位问题

```bash
# 开始二分查找
git bisect start

# 标记当前版本有问题
git bisect bad

# 标记已知正常版本
git bisect good <commit-hash>

# 测试当前版本并标记
git bisect good  # 如果正常
git bisect bad   # 如果有问题

# 使用脚本自动测试
git bisect run <command>

# 重置二分查找
git bisect reset

# 查看二分查找日志
git bisect log
```

### 子模块管理

```bash
# 添加子模块
git submodule add <repository-url> <path>

# 克隆包含子模块的仓库
git clone --recursive <repository-url>

# 初始化子模块
git submodule init

# 更新子模块
git submodule update

# 更新子模块到其配置的远端跟踪分支（随后在父仓库提交引用变化）
git submodule update --remote

# 更新子模块并递归
git submodule update --init --recursive

# 查看子模块状态
git submodule status

# 删除子模块
git submodule deinit <path>
git rm <path>
```

### 补丁操作

```bash
# 生成补丁文件
git format-patch -1 <commit-hash>

# 生成最近 3 次提交的补丁（数字按实际需求修改）
git format-patch -3 HEAD

# 生成两个提交之间的补丁
git format-patch <commit1>..<commit2>

# 应用补丁
git apply <patch-file>

# 检查补丁是否可用
git apply --check <patch-file>

# 应用邮件格式补丁并创建提交
git am <patch-file>

# 应用一系列补丁
git am *.patch

# 跳过失败的补丁
git am --skip

# 解决冲突后继续应用
git am --continue

# 放弃应用补丁
git am --abort
```

## 15. 清理与优化

### 垃圾回收

```bash
# 手动触发垃圾回收
git gc

# 激进模式垃圾回收
git gc --aggressive

# 自动垃圾回收
git gc --auto

# 检查仓库对象
git fsck

# 验证完整性和连接性
git fsck --full

# 低层维护：通常交给 git gc，不应日常手动清理可恢复对象
# git prune

# 优化仓库
git repack
```

### 清理命令

```bash
# 查看清理帮助
git clean -h

# 预览要删除的文件
git clean -n

# 删除未追踪的文件
git clean -f

# 删除未追踪的目录
git clean -fd

# 删除未跟踪文件（包括被忽略的文件）；仅删除忽略文件用 -X
git clean -fx

# 交互式清理
git clean -i

# 移除追踪但忽略的文件
git rm --cached <filename>

# 从版本库中删除文件
git rm <filename>

# 删除目录
git rm -r <directory>
```

## 16. 调试与诊断

### 查看变更历史

```bash
# 查看每行代码的最后修改
git blame <filename>

# 仅查看第 10 至 20 行的归属信息
git blame -L 10,20 <filename>

# 忽略空白字符
git blame -w <filename>

# 显示完整提交哈希
git blame -l <filename>

# 检测同一文件中移动或复制的行
git blame -M <filename>

# 检测跨文件复制或移动的行
git blame -C <filename>

# 查找文本何时出现
git log -S "text" --source --all

# 查找新增或删除的内容
git log -G "regex" --source --all

# 查看某个函数的变更历史
git log -L :function-name:<filename>
```

### 仓库信息查看

```bash
# 查看索引中跟踪的文件
git ls-files

# 查看 HEAD 提交树顶层条目
git ls-tree HEAD

# 查看未合并的文件
git ls-files -u

# 查看被忽略的文件
git ls-files --others -i --exclude-standard

# 递归列出 HEAD 提交中的文件路径（不是当前工作区）
git ls-tree -r HEAD --name-only

# 显示索引信息
git ls-files --stage

# 统计代码行数
git ls-files -z | xargs -0 wc -l

# 查看提交活跃度
git shortlog -sn
git shortlog -sne
```

## 17. 协作工作流

### 处理冲突

```bash
# 查看冲突文件
git status

# 使用工具解决冲突
git mergetool

# 采用当前分支版本
git checkout --ours <filename>
git checkout HEAD -- <filename>  # 旧语法

# 采用合并分支版本
git checkout --theirs <filename>

# 标记冲突已解决
git add <filename>

# 查看冲突类型
git ls-files -u

# 查看三方差异
git diff --base <filename>
git diff --ours <filename>
git diff --theirs <filename>
```

### 拣选与樱桃拣选

```bash
# 拣选单个提交
git cherry-pick <commit-hash>

# 拣选多个提交
git cherry-pick <commit1> <commit2>

# 拣选范围（不含左端；先检查提交列表）
git cherry-pick <commit1>..<commit2>

# 拣选但不自动提交
git cherry-pick -n <commit-hash>

# 继续拣选（解决冲突后）
git cherry-pick --continue

# 跳过当前拣选
git cherry-pick --skip

# 放弃拣选
git cherry-pick --abort

# 拣选并编辑提交信息
git cherry-pick -e <commit-hash>
```

### 变基远程分支

```bash
# 从上游变基
git pull --rebase

# 设置默认变基
git config --global pull.rebase true

# 变基到远程分支
git rebase origin/main

# 变基并保留合并提交
git rebase --rebase-merges origin/main

# 交互式变基远程分支
git rebase -i origin/main

# 推送变基后的分支
git push --force-with-lease
```

## 18. 工作树管理

```bash
# 添加工作树
git worktree add <path> <branch>

# 添加并创建新分支
git worktree add -b <new-branch> <path> <start-point>

# 列出所有工作树
git worktree list

# 锁定工作树
git worktree lock <path>

# 解锁工作树
git worktree unlock <path>

# 删除工作树
git worktree remove <path>

# 清理工作树元数据
git worktree prune
```

## 19. 归档与导出

```bash
# 创建代码归档
git archive --format=zip HEAD > archive.zip

# 创建tar归档
git archive --format=tar HEAD > archive.tar

# 导出指定分支
git archive --format=zip --output=archive.zip main

# 导出指定提交
git archive --format=zip <commit-hash> > archive.zip

# 导出子目录
git archive --format=zip HEAD:subdirectory > archive.zip

# 添加前缀
git archive --format=zip --prefix=project-name/ HEAD > archive.zip

# 使用管道创建tar并压缩
git archive HEAD | gzip > archive.tar.gz
git archive HEAD | bzip2 > archive.tar.bz2
```

## 20. 配置管理

### 配置文件位置

```bash
# 系统级配置 /etc/gitconfig
git config --system --list

# 全局配置 ~/.gitconfig
git config --global --list

# 仓库级配置 .git/config
git config --local --list

# 编辑配置文件
git config --global --edit

# 删除配置项
git config --global --unset <key>

# 添加多值配置
git config --global --add <key> <value>
```

### 常用配置示例

```bash
# 设置别名
git config --global alias.co checkout
git config --global alias.br branch
git config --global alias.st status
git config --global alias.lg "log --oneline --graph --all"
git config --global alias.unstage "reset HEAD --"
git config --global alias.last "log -1 HEAD"
git config --global alias.visual "!gitk"

# 设置代理
git config --global http.proxy http://proxy.example.com:8080
# HTTPS URL 同样由 http.proxy 配置控制；按实际代理协议填写
git config --global --unset http.proxy

# 设置差分析工具
git config --global merge.tool vimdiff
git config --global diff.tool vimdiff

# 设置缓存
# Linux 等支持 Unix socket 的环境可使用 cache；Windows/macOS 优先用系统凭据管理器
git config --global credential.helper cache
git config --global credential.helper 'cache --timeout=3600'

# 性能设置依 Git 版本、系统、仓库规模而定；先查看配置，不盲目覆盖默认值
git config --show-origin --get core.preloadindex
git config --show-origin --get gc.auto
```

## 21. 别名与快捷命令

```bash
# 创建复杂别名
git config --global alias.graph "log --graph --oneline --all --decorate"

# 创建包含参数的别名
git config --global alias.newbranch '!f() { git switch -c "$1"; }; f'

# 创建命令组合
git config --global alias.sync '!git pull --ff-only && git push'

# 创建shell命令别名
# 不建议用未校验参数的 alias 自动写 .gitignore，手动编辑并检查 diff。

# 查看所有别名
git config --global --get-regexp alias

# 常用别名示例
# git st = git status
# git ci = git commit
# git br = git branch
# git co = git checkout
# git df = git diff
# git lg = git log --oneline --graph
# git undo = git reset --soft HEAD^
```

## 22. 故障排除

### 常见问题解决

```bash
# 恢复已删除的分支
git reflog
git checkout -b <branch-name> <commit-hash>

# 修复分离HEAD状态
git branch <new-branch>
git checkout <new-branch>

# 处理 "fatal: refusing to merge unrelated histories"
# 只有明确需要合并两个独立项目的历史时才使用
git pull --no-rebase origin main --allow-unrelated-histories

# 修改错误的作者信息
git commit --amend --author="New Author <email@example.com>"

```

### 性能诊断

```bash
# 显示 Git 内部子程序的搜索路径
git --exec-path

# 查看Git版本
git --version

# 调试模式执行命令
GIT_TRACE=1 git push origin main

# 查看性能统计
GIT_TRACE_PERFORMANCE=1 git clone <url>

# 查看打包信息
git verify-pack -v .git/objects/pack/*.idx

# 查看仓库大小
git count-objects -vH

# 查找大文件
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | awk '/^blob/ {print substr($0,6)}' | sort --numeric-sort --key=2 | tail -10
```

## 23. 安全性

### GPG签名

```bash
# 配置GPG密钥
git config --global user.signingkey <key-id>

# 对提交进行签名
git commit -S -m "signed commit"

# 对标签进行签名
git tag -s <tag-name> -m "signed tag"

# 验证签名
git log --show-signature

# 验证标签签名
git tag -v <tag-name>

# 要求所有提交都有签名
git config --global commit.gpgsign true
```

### 敏感信息处理

```bash
# 将 config/secrets.yml 单独写入 .gitignore；不要把真实凭据写入命令历史

# 在确有需要的仓库忽略工作区执行位变化（不是忽略所有权限）
git config core.fileMode false

# 按普通测试字符串查找数量变化的提交；不能替代专门的秘密扫描器
git log -S "example-token-name" --source --all
```

## 24. 进一步实用技巧：日志、文件历史与发布

### 查找一个改动究竟在哪次提交发生

```bash
git log --oneline --all -- README.md
git log -p -- README.md
git show HEAD:README.md
git diff HEAD~1 HEAD -- README.md
```

`--` 用于分隔修订名和路径，防止文件名与分支名混淆。`git show HEAD:README.md` 只打印提交中的内容，不会覆盖本地文件。需要找回旧版本时，先输出到另一个临时文件比较，再决定是否 restore。

### GitHub Pages 与发布检查

部署前确认 GitHub 仓库的 Pages 配置选择了正确分支和目录，入口文件名称通常为 `index.html`，访问路径及大小写必须与实际部署一致。`git push` 成功只代表提交已上传，不代表自动部署成功；还应在 GitHub Actions 或 Pages 部署记录中确认结果。项目若使用构建工具，应确认工作流发布的是实际构建产物，且不能上传包含密钥的 `.env`。

### Git 标签与可重现版本

发布稳定版前在对应提交建立附注标签，如 `git tag -a v1.0.0 -m "Release 1.0.0"`，检查 `git show v1.0.0` 后用 `git push origin v1.0.0` 上传。标签不是分支，不会随着后续 commit 自动移动；已发布标签原则上不随意改写。GitHub Release 是平台的发布记录，可附加构建产物，但与 Git 标签本身不同。

## 官方参考与版本核验

- https://git-scm.com/docs
- https://git-scm.com/docs/git-reset
- https://git-scm.com/docs/git-push
- https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
- https://docs.github.com/en/authentication/connecting-to-github-with-ssh

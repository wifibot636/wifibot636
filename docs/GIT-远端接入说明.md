# Git 远端接入说明

> 状态（2026-12-01 10:26）：本地仓库已建好并完成基线提交，**尚未推送**。
> 原因是本机目前没有任何远端凭据（详见 §1）。本文给出三条可执行路径，
> 你只需提供「仓库 URL + 令牌」两样东西，我这边一条命令即可接上。

---

## 0. 本地现状（已完成）

| 项 | 值 |
|---|---|
| 仓库根 | `E:\6_harness\car-edc` |
| 分支 | `main` |
| 基线 commit | `298cada652d5a5976b52bf08f0af73297325068a`（`298cada`）|
| 提交者 | `zhuziheng <zhuziheng@local>`（仓库级配置，本机无全局配置）|
| 纳入文件 | **2681** 个，工作区 **193.3 MB** |
| `.git` 体积 | **48.3 MB**（pack 48.0 MB；hw 里多份 EasyEDA 副本高度相似，delta 压缩收益大）|
| 最大单文件 | 2.1 MB（`hw/car-edc-hw-v1/sch/Schematic1/P13.esch2`），**无 >100 MB 文件** |

### 已排除（不进仓库，共 4825 个文件 / 1916 MB）

| 路径 / 规则 | 体积 | 原因 |
|---|---|---|
| `STM32F401&411CxU6 KIT/` | 1762 MB | 厂商 SDK / 工具 / datasheet，可随时重新下载 |
| `lcd_cdc/lcd_cdc/MDK-ARM/STM32F411CEU6/` | 55.1 MB | Keil 编译输出（148 个 `.o/.d/.crf/.lst`）|
| `F4_LCD/MDK-ARM/F4_LCD/`、`build/obj/` | 44.3 MB | Keil 编译输出 |
| `f4_vcp_dash/build-gcc/build/`、`build_*/` | 25.7 MB | ARM GCC 编译输出（9 个变体目录）|
| `_archive/lcd_cdc.rar` | 11.9 MB | 归档压缩包 |
| `hw/_pilot/.easyeda/` | 5.3 MB | EasyEDA daemon 临时产物 |
| `_scratch/` | 3.9 MB | 临时分析/补丁脚本 |
| 其余（`*.o/.d/.elf/.map/.lst`、`__pycache__`、`.easyeda` 等） | ~7 MB | 编译与运行中间件 |

### 已纳入的重点内容

- `交付/01-固件/*.hex`（2 个发布件：仪表盘 dev-v2d、赛车 v2e5）—— **`*.hex` 没有被一刀切忽略**
- `hw/` 原理图/PCB 工程（含 `_pilot`、`_probe` 备份与 PNG 导出）
- `f4_vcp_dash/`、`f4_kit_147/`、`F4_LCD/`、`lcd_cdc/` 源码 + 链接脚本 + Makefile
- `mech/` 结构脚本与导出、`f4-preview/` 预览工程与固件、`docs/` 文档、三个 `README-*.md`

### 为什么现在推不了（缺什么）

已逐一核查，**没有任何可用凭据**：

- `git config --global --list` → 只有 `safe.directory=E:/3_deepseek`
- `%USERPROFILE%\.gitconfig` → 同上，无 `[user]`、无 `[credential]`
- `%USERPROFILE%\.git-credentials` → 不存在
- `%APPDATA%\GitHub CLI` → 不存在，`gh` 命令也没有
- `%USERPROFILE%\.ssh` → 无密钥
- 环境变量 → 只有 `GIT_PAGER`，无 `GIT_*` / `GITHUB_TOKEN` 之类
- `E:\3_deepseek`（已知 safe.directory 的仓库）→ **没有任何 remote**，仅本地 `master`

所以需要你提供：**① 一个空仓库的 URL；② 一个有写权限的令牌（或 SSH 私钥）**。

---

## 1. 通用接法（三种路径都走这一条命令）

```powershell
# 1) 两行环境变量（令牌只存在于当前进程/会话）
$env:CAR_EDC_GIT_URL   = 'https://github.com/<你的账号>/car-edc.git'
$env:CAR_EDC_GIT_TOKEN = '<粘贴令牌>'

# 2) 一条命令接上并推送
cd E:\6_harness\car-edc
powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
```

脚本行为（`tools\git-push.ps1`）：

1. 校验 `.git` 存在、`CAR_EDC_GIT_URL` 非空；
2. `git remote add/set-url origin <干净 URL>`（**URL 里不带令牌**）；
3. 把令牌临时拼进一次性 push URL 执行 `git push`，按域名自动选用户名
   （GitHub → `x-access-token`，GitLab/Gitee → `oauth2`）；
4. 成功后把本地 `main` 的上游指到 `origin/main`，并打印校验命令；
5. 失败时打印 git 原始报错（令牌已替换成 `***`），退出码透传；
6. **令牌不落盘**：不写 `.git/config`、不写 `~/.git-credentials`。

> 推完记得 `Remove-Item Env:CAR_EDC_GIT_TOKEN`，或直接关掉这个终端。

---

## 2. 路径 A：GitHub + PAT（推荐个人用）

**你需要提供两样东西：**

1. **仓库 URL**：先在 GitHub 网页建一个**空**仓库（不要勾 README / .gitignore / license），
   形如 `https://github.com/<账号>/car-edc.git`
2. **PAT**：
   - classic：Settings → Developer settings → Personal access tokens → 勾 `repo`
   - 或 fine-grained：只授权这个仓库的 `Contents: Read and write`
   - 形如 `ghp_xxxxxxxx` / `github_pat_xxxxxxxx`

**一条命令：**

```powershell
$env:CAR_EDC_GIT_URL='https://github.com/<账号>/car-edc.git'
$env:CAR_EDC_GIT_TOKEN='ghp_xxx'
powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
```

体积校验：GitHub 单文件上限 100 MB（本仓库最大 2.1 MB，安全），仓库建议 <1 GB
（首次只传 ~48 MB pack，安全）。

---

## 3. 路径 B：Gitee + 私人令牌

**你需要提供：**

1. **仓库 URL**：Gitee 新建空仓库，形如 `https://gitee.com/<账号>/car-edc.git`
2. **私人令牌**：Gitee → 设置 → 私人令牌 → 生成，勾 `projects`（仓库读写）

**一条命令：**（同上，换 URL 即可）

```powershell
$env:CAR_EDC_GIT_URL='https://gitee.com/<账号>/car-edc.git'
$env:CAR_EDC_GIT_TOKEN='<Gitee 私人令牌>'
powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
```

注意：Gitee 免费仓库有 500 MB 总容量 / 单文件 100 MB 限制。当前 193 MB 可以放下，
但后续若要加 SDK 或大 PDF，建议先瘦身（删 `hw/_probe` 备份、`f4-preview` 历史 bin/hex）。

---

## 4. 路径 C：公司内网 GitLab

**你需要提供：**

1. **仓库 URL**：形如 `http://git.<公司域名>/<group>/car-edc.git`（或 https）
2. **Personal Access Token**：GitLab → Preferences → Access Tokens → 勾 `write_repository`
   （如需建仓库再加 `api`）

**一条命令：**

```powershell
$env:CAR_EDC_GIT_URL='http://git.<公司域名>/<group>/car-edc.git'
$env:CAR_EDC_GIT_TOKEN='<GitLab PAT>'
powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
```

内网注意：

- 若 GitLab 是**自签 https 证书**，先 `git config --global http.sslVerify false`（仅该内网域名建议用
  `git config --global http."https://git.<域名>/".sslVerify false` 收紧范围）；
- 若只开放 SSH，用下面的 §5；
- 若机器要走 http 代理：`$env:HTTPS_PROXY='http://proxy:port'` 后再跑脚本。

---

## 5. 可选：SSH 方式（需要私钥）

本机目前 `%USERPROFILE%\.ssh` 为空。若你有现成私钥，把它放到
`%USERPROFILE%\.ssh\id_ed25519`（或 `id_rsa`），然后：

```powershell
$env:CAR_EDC_GIT_URL='git@github.com:<账号>/car-edc.git'   # 或 git@gitlab...
powershell -ExecutionPolicy Bypass -File tools\git-push.ps1
```

不需要 `CAR_EDC_GIT_TOKEN`；脚本走 `git push -u origin main`。
若要新生成密钥（**需你确认后**再执行，生成后公钥要你自己贴到远端）：

```powershell
ssh-keygen -t ed25519 -C "zhuziheng@local" -f "$env:USERPROFILE\.ssh\id_ed25519"
Get-Content "$env:USERPROFILE\.ssh\id_ed25519.pub"
```

---

## 6. 推送后自检

```powershell
cd E:\6_harness\car-edc
git remote -v                       # origin 应为干净 URL（无令牌）
git log --oneline origin/main       # 应包含 298cada baseline: ...（共 3 个提交）
git status -sb                      # ## main...origin/main
```

若 `origin/main` 查不到，说明 push 实际失败，把脚本打印的 git 原始报错发我。

---

## 7. 常用后续操作

```powershell
git -C E:\6_harness\car-edc status -sb
git -C E:\6_harness\car-edc add -A
git -C E:\6_harness\car-edc commit -m "fw: ..."
git -C E:\6_harness\car-edc push
```

回滚基线（未推送前）：`git reset --soft HEAD~1`；已推送后不要 rebase 公共历史。

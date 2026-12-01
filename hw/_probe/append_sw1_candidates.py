# -*- coding: utf-8 -*-
import io, os
base = r'E:\6_harness\car-edc\hw\car-edc-hw-v1'
docs = r'E:\6_harness\car-edc\docs'

cc = os.path.join(base, 'exports', 'car-edc-hw-v1_coord-check-v0.3g.md')
add = """

## SW1 电源开关 1A 换型候选（Lead m02152，2026-11-30）

现开关 `SS12D00G3_C50377147` 额定仅 **0.5A**（V3 峰值 0.6~1A，不够）；13×6 是结构开口，不是本体（本体 8.8×3.8）。

| 候选 | LCSC | 额定 | 本体 L×W×H (mm) | 拨柄 | 焊盘(实测) | 内伸到 case x | 盘缘间隙 | 左壁开口需求 |
|---|---|---|---|---|---|---|---|---|
| A（推荐）SS-12D10 系列 | **C319013**（3A，L3 柄） | 3A | 12.7×6.7×6.4 | 3mm | 3 脚 x=−4.7/0/+4.7, y=0 | 2.5+6.7=**9.2** | **1.8mm ✓** | 13.0×6.5（现 13×6 → z +0.5） |
| B SK-12D02 弯插 | **C2930976**（1A，G040 柄） | 1A | 8.6×4.7×8.5 | 4mm | 信号 x=−2/0/+2；固定脚 x=±4.1 | 2.5+4.7=**7.2** | **3.8mm ✓✓** | ≈9.5×5.2（需 mech 改小） |

- 安装口径（两者相同）：**长边沿 y（贴左壁）、拨柄朝 −x 穿左壁、行程沿 y**；内伸 = 本体短边。
- mech 建模内包络 x≤10.5：A 余量 1.3mm、B 余量 3.3mm，均满足；盘缘 keepout x_min = 11.0 两者都不碰。
- A 的等价变体：C22355762（3A/G5）、C2884745（3A/L4R）；1A 同尺寸省钱版 C5146663（L10）、C5146673（L8）、C5146669（L3R）。
- B 的等价变体：C5446807（G020/H6.5）、C5446808（G030/H7.5）、C2930975（G050/H9.5）。
- Datasheet：A https://item.szlcsc.com/datasheet/SS-12D10L3/300105.html ；B https://item.szlcsc.com/datasheet/SK-12D02-G040/3269893.html
- 状态：**候选未锁定**（等 Lead 拍板）；拍板后才更新 CSV SW1 行 / BOM / 原理图符号封装。
- 风险：额定值取自 EDA 库 `otherProperty["Current Rating"]`，需下单前按手册复核；拨柄长度按型号后缀推断；两件均为 TH，焊点在底面左条带，与电池投影（board x −22..+18）及盘缘均不冲突。

详见 `exports\\car-edc-hw-v1_SW1-candidates-v0.3g.md`。
"""
with io.open(cc, 'a', encoding='utf-8') as f:
    f.write(add)
print('coord-check appended', os.path.getsize(cc))

chg = os.path.join(base, 'CHANGELOG-v0.3.md')
sec = """
## 12.12 SW1 电源开关 1A 换型候选（2026-11-30，Lead m02152）

- **问题**：现 `SS12D00G3_C50377147`（C50377147）额定 0.5A，V3 峰值 0.6~1A 不够；且 13×6 为结构开口、不是本体（本体 8.8×3.8）。
- **筛选**（EDA 系统库，按 `Current Rating ≥ 1A` + SPDT + 3 脚滑动/拨动）：候选 A **C319013**（`SS-12D10L3`，3A，12.7×6.7×6.4，柄 3mm，焊盘 x=−4.7/0/+4.7）；候选 B **C2930976**（`SK-12D02-G040` 弯插，1A，8.6×4.7×8.5，柄 4mm，信号脚 x=−2/0/+2 + 固定脚 ±4.1）。
- **安装口径**：两者均「长边沿 y、拨柄朝 −x 穿左壁、行程沿 y」；内伸 = 短边 → A 到 case x 9.2（盘缘 11.0，净 1.8）、B 到 case x 7.2（净 3.8）；mech 内包络 x≤10.5 都满足。
- **开口影响**：A 只需把左壁开口从 13×6 调到 13.0×6.5（z +0.5）；B 需改小到 ≈9.5×5.2。
- 等价变体与 datasheet：见 `exports\\car-edc-hw-v1_SW1-candidates-v0.3g.md` 与 `exports\\car-edc-hw-v1_coord-check-v0.3g.md` 末节。
- **状态**：候选未锁定，等 Lead 拍板；拍板后再改原理图 SW1 符号/封装、BOM（C50377147→新料号）、CSV SW1 行与 coord-check 记录。未布线未投板。
"""
with io.open(chg, 'a', encoding='utf-8') as f:
    f.write(sec)
print('changelog appended', os.path.getsize(chg))

d = os.path.join(docs, 'hw-v03-原理图与布局说明.md')
sec2 = """
## §8.11 SW1 电源开关换型候选（2026-11-30，Lead m02152）

- 现开关 SS12D00G3（C50377147）额定 0.5A，不够 V3 峰值 0.6~1A；13×6 是结构开口而非本体（本体 8.8×3.8）。
- 两个候选（均 SPDT、3 脚信号、TH、长边沿 y、拨柄朝 −x 穿左壁）：
  - **A（推荐）C319013 `SS-12D10L3`，3A，本体 12.7×6.7×6.4，柄 3mm**；内伸到 case x 9.2，盘缘间隙 1.8mm；左壁开口 13×6 只需 z +0.5 → 13.0×6.5。
  - **B C2930976 `SK-12D02-G040`，1A，本体 8.6×4.7×8.5，柄 4mm**；内伸 case x 7.2，间隙 3.8mm；左壁开口要改小到 ≈9.5×5.2。
- 详细数据/等价变体/datasheet：`hw\\car-edc-hw-v1\\exports\\car-edc-hw-v1_SW1-candidates-v0.3g.md`。
- 待 Lead 拍板后再同步：原理图 SW1 符号/封装、BOM、v0.3g CSV 的 SW1 行、coord-check 的「长边沿 y / 内伸 x≤? / 行程方向」。
"""
with io.open(d, 'a', encoding='utf-8') as f:
    f.write(sec2)
print('docs appended', os.path.getsize(d))

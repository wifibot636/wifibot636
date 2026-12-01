# -*- coding: utf-8 -*-
"""_append_readme_v45c.py - v4.5 frozen-candidate status (Lead m04321)."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V4-屏仓-v4.1草案.md")
extra = """
### 7. v4.5 状态（2026-11-30 定）

- **v4.5 冻结为“屏仓候选”**：不 present、不打印、不转正式包；**v3.3e 仍是唯一正式交付**。
- 用户决定等 **PCB 回来后再打**，压框/整壳打印暂停；**定稿条件 = PCB 返回后的 FIT 验证**
  （屏 36.28×19.36 入 36.6×19.7 腔、压框 0.9、0.3 压缩泡棉、2×M2×3.0、FPC 180°+90° 折弯）。
- **泡棉规格**：0.5–0.6 mm 厚、压缩率 30–50%（压缩后 0.3 mm）的回弹泡棉/硅胶条。
- **螺钉**：默认 **M2×3.0**（盲孔 19.4–21.9、0.1 顶皮、咬合 2.3）；**M2×2.5 为备选**（余量 0.7、咬合 1.8）。
- 交付清单已登记到 `exports\\README-交付清单.md` 的候选区（只登记路径，未挪文件）。
"""
s = io.open(p, encoding="utf-8").read()
if "### 7. v4.5 状态" not in s:
    s = s.rstrip() + extra
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("README-V4 size", os.path.getsize(p))

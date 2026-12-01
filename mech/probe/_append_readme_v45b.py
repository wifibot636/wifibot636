# -*- coding: utf-8 -*-
"""_append_readme_v45b.py - correction note: blind pilot + M2x3.0."""
import io
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(HERE, "README-V4-屏仓-v4.1草案.md")
extra = """
### 6. 修正（2026-11-30，按 Lead 审核）

- **螺钉长度**：原写 M2×4 错误。M2×4 螺纹从 18.7 起、到 22.7，会穿出 22.0 顶面 → 改 **M2×3.0**
  （螺纹 18.7–21.7，导孔端 21.9，余 0.2）。
- **柱内导孔原来是通孔**（`build_v4_5.py` 的 pilot 减除没有上限，一直切到 z22.0）→ 已修成
  **盲孔 19.4–21.9（Ø1.6×2.5，留 0.1 顶皮）**；复核 `inside_point`：21.85 void / 21.95 solid。
- 壳件重出：front A 6372 tris / 318,684B，front B 5568 tris；后壳 9026 tris / 451,384B 不变；
  三件 watertight，点检查 0 失败。
- 若想保留 M2×2.5：螺纹 18.7–21.2，导孔 21.9 仍有 0.7 余量，咬合约 1.8（可行但少 0.5）。
"""
with io.open(p, "a", encoding="utf-8", newline="\n") as f:
    f.write(extra)
print("appended ->", os.path.getsize(p))

---
name: xiwangmu-closedloop
description: 全域真值审核闭环：资产流入即校验，哈希防篡改、边界合规双维把关，终审确权归档，巡检冻结篡改件。
---

# 西王母闭环内核（Xiwangmu Closed-Loop）

当需要资产确权、防篡改拦截、终审归档与周期巡检时使用。五层闭环：生成流入→双维校验→终审确权→异常回流→周期巡检。

## 用法

```python
from xiwangmu import XiwangmuLoop, MemoryStore, Asset
loop = XiwangmuLoop(MemoryStore())
loop.inflow(asset); loop.dual_check(asset); loop.final_review(asset)
loop.patrol()   # 周期巡检，篡改自动冻结
```

## 输出说明

判定结果 W(A)（哈希×边界×合规全真才放行）；归档件绑 DID、进索引；巡检日志永久追加。

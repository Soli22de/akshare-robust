# akshare-robust

A股量化工具的共用容灾层 —— 让 akshare 调用在 East Money / Sina / 其他数据源之间自动 fallback。

被 `treasury-repo-alert` / `ipo-alert` / `etf-premium-alert` 共用。

## 为什么需要

东方财富 API 有 IP 风控：短时间多次调用会触发**完全封 IP** 30 分钟（不是限速，是 TCP 断流）。
生产部署 1 天 1 次 cron 不触发，但单点依赖东方财富 = 单点故障。

`fetch_robust.py` 提供链式 fallback：先试主源（akshare 包装的 East Money），失败自动切 Sina raw API。

## 用法

```python
from fetch_robust import fetch_with_chain

quotes = fetch_with_chain([
    lambda: fetch_eastmoney(),
    lambda: fetch_sina(),
])
```

详见每个工具仓库内的 `alert.py` 怎么集成。

## 已知数据源备用清单

| 主源 | Fallback | 验证状态 |
|---|---|---|
| `ak.bond_sh_buy_back_em()`（东财回购）| Sina `hq.sinajs.cn/list=sh204001,...` | ✅ |
| `ak.fund_etf_spot_em()`（东财 ETF）| 待补 | ⏳ |
| `ak.stock_new_ipo_cninfo()`（巨潮新股）| 待补 | ⏳ |

## License

MIT

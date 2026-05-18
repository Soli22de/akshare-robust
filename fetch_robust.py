"""
akshare 数据获取工具 — 链式重试 + fallback

用法：
  from fetch_robust import fetch_with_retry, fetch_with_chain

  # 简单重试
  data = fetch_with_retry(lambda: ak.bond_sh_buy_back_em(), max_retries=3)

  # 链式 fallback（按顺序试，第一个成功则返回）
  data = fetch_with_chain([
      ("eastmoney", lambda: ak.bond_sh_buy_back_em()),
      ("sina", fetch_quotes_sina),
  ])
"""

from __future__ import annotations

import logging
import time
from typing import Any, Callable

logger = logging.getLogger(__name__)


def fetch_with_retry(
    fn: Callable[[], Any],
    max_retries: int = 3,
    retry_delay: float = 2.0,
    exc_types: tuple = (Exception,),
) -> Any:
    """重试包装。成功返回结果，全部失败抛出最后一次异常。"""
    last_exc = None
    for attempt in range(max_retries):
        try:
            return fn()
        except exc_types as e:
            last_exc = e
            if attempt < max_retries - 1:
                logger.debug("retry %d/%d: %s", attempt + 1, max_retries, e)
                time.sleep(retry_delay)
    raise last_exc  # type: ignore


def fetch_with_chain(
    sources: list[tuple[str, Callable[[], Any]]],
    fail_silently: bool = True,
) -> tuple[str, Any] | None:
    """链式 fallback。按 (name, fn) 顺序试，第一个成功返回 (name, result)。
    全部失败返回 None（fail_silently=True）或抛出最后一个异常。"""
    last_exc = None
    for name, fn in sources:
        try:
            result = fn()
            if result is not None:
                return name, result
        except Exception as e:
            last_exc = e
            logger.debug("source %s failed: %s", name, e)
    if not fail_silently and last_exc:
        raise last_exc
    return None

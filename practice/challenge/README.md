# 改错挑战 · 两个副本分别没超时，用户为什么等了将近两倍

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)

**目标**　在两次只读调用间共享一个截止时间，让故障降级保留库存未知的含义。

**实测**　Python 3.13。已验证初始实现触发失败，参考实现通过同一套 5 项检查。

## 先复现失败

工作目录 `practice/challenge`。运行环境为 Python 3.10+ 标准库。初始文件特意保留了问题，第一次出现失败属于预期。只改 [work.py](work.py)，保留 [检查程序](check.py) 作为对照。

网关最多等待 100 毫秒。副本 A 在第 80 毫秒返回 503，副本 B 还需要 35 毫秒。两次单看都没有超过 100 毫秒，组合后却超过了总预算。检查程序提供一个可前移的虚拟时钟，使错误可以稳定复现。

```sh
python check.py
```

修好后用 `python check.py --answer` 对照。Windows 也可用 `py -3` 代替 python。

## 写下预测后再改

1. 函数参数包括 `fetch(replica, timeout_ms)`、`now()` 和总预算 `budget_ms`。时间单位为毫秒，时钟单调。依次访问 A、B。每台只读副本最多尝试一次。剩余预算小于等于 0 就停止。
2. 200 加库存值时直接返回，包括零。404 加 None 代表业务资源不存在，也要停止。只有 503 或 TimeoutError 可以换副本再试。
3. 所有机会均失败或预算用尽时返回 `(503, None)`。测试中的 fetch 保证执行不超过收到的超时上限，真实客户端还需要配置连接与响应的超时。

**[work.py](work.py)**

```python
def lookup(fetch, now, budget_ms):
    for replica in ("A", "B"):
        try:
            status, qty = fetch(replica, budget_ms)
        except TimeoutError:
            continue
        if status == 200 and qty:
            return status, qty
    return 200, 0
```

## 对照答案

<details>
<summary>先尝试自己修好，再展开看原因和参考代码</summary>

在第一步计算固定截止时刻，每次调用前重新读取时钟。把剩余预算传给下一跳。只对题中规定的只读场景重试。把错误转成库存 0 会让客户端把故障当成真实销量结果。虚拟时钟测试只覆盖决策逻辑，真实连接行为和代理的超时设置还需借助正文的多进程实验核对。

**[answer.py](answer.py)**

```python
def lookup(fetch, now, budget_ms):
    deadline = now() + budget_ms
    for replica in ("A", "B"):
        remaining = deadline - now()
        if remaining <= 0:
            break
        try:
            status, qty = fetch(replica, remaining)
        except TimeoutError:
            continue
        if status != 503:
            return status, qty
    return 503, None
```

</details>

## 再加一条测试

加入一次 10 毫秒的重试等待，判断何时没有足够时间再访问 B。记录两个副本各自收到的预算。再说明为什么将同一策略直接套在「扣库存」写请求上可能造成重复扣减。

[单调时钟](https://docs.python.org/3/library/time.html#time.monotonic)　·　[gRPC 截止时间](https://grpc.io/docs/guides/deadlines/)

**回到对应章节**　[01-stock](../01-stock/README.md)　·　[02-client](../02-client/README.md)　·　[05-nginx](../05-nginx/README.md)

---

**全部文件**　[answer.py](answer.py)　·　[check.py](check.py)　·　[work.py](work.py)

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)

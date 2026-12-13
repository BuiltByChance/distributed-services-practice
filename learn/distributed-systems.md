# 分布式系统里的超时为什么不能当作“对方没有执行”

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stock/README.md)　·　[独立练习](../practice/01-stock/README.md#try-b0602)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[Node.js 进程、Map、require 与导出](basics/node-data.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[微服务架构](microservices.md)

两个程序靠发送消息协作，即使都在你电脑上运行，也已经能表现出许多分布式系统的问题。一个进程还活着，另一个可以先停掉。请求可以送达，响应却可能在调用者放弃后才回来。每一边只看见自己能观察的部分。

## 把 550 毫秒与 180 毫秒放到同一张纸上

在 `practice/01-stock` 的终端 A 执行 `node stock.mjs 8411 A`。打开 stock.mjs，找到最后的 `setTimeout(send, 550)`。访问 /slow/1 时，它要过大约 550 毫秒才运行 send。访问 /stock/1 则直接执行。两个入口都查同一份库存。

终端 B 在这个目录新建 `timing.py`，执行 `python timing.py`。

```python
from urllib.request import urlopen
from time import monotonic
import json

for kind, limit in [("stock", 2), ("slow", 0.18), ("slow", 2)]:
    start = monotonic()
    try:
        with urlopen(f"http://127.0.0.1:8411/{kind}/1", timeout=limit) as reply:
            print(kind, limit, json.load(reply)["left"])
    except TimeoutError:
        print(kind, limit, "等不及了")
    print(round((monotonic() - start) * 1000), "ms")
```

for 每次将一对数据拆成路径名称和等待设置。0.18 秒是 180 毫秒。monotonic 返回适合测量时间差的单调时钟读数。两次相减后乘 1000 换成毫秒，round 取整。它测到的是本端的经历。典型顺序是很快得到 2、约 180 毫秒后报告等不及、约 550 毫秒后得到 2。环境会影响准确时间。urllib 的 timeout 限制底层的某些阻塞操作，不是一份覆盖所有步骤的精确总时限。

## 把失败放在不同位置

假设以后不只读取，还要发起借阅。下表三次都可能让目录一侧看到「等待超时」。

| 请求走到了哪里 | 库房实际结果 | 立刻再发同一笔借阅的风险 |
| --- | --- | --- |
| 到达前就遇到问题 | 尚未扣减 | 新请求可能首次成功 |
| 到达且处理很慢 | 可能还在执行 | 两笔同时推进 |
| 已扣减，只是回复没有及时回来 | 已经成功 | 可能重复扣减 |

所以调用方要区分「明确被拒」「明确成功」「尚不确定」。超时只能给出第三种信息。这里的 GET 只读，无需担心重复扣减，但重试仍然会增加负载。实际写请求常给同一笔操作一个固定标识，让服务端能识别重试并返回已保存的结果，前提是服务端把识别与实际变更可靠地结合。

## 再想一想局部失败

目录和库存并没有一个统一的健康开关。目录服务活着、库存服务超时、网页还能显示书名，这三件事可以同时发生。把目录也停掉，此时浏览器可能得到连接失败，连那份部分结果都没有。要定位问题，先找哪一段发生等待、哪一段返回明确状态，再决定是否重试。

<details>
<summary>估算题　给一次页面请求留 600 毫秒，串行尝试三次，每次最多想等 250 毫秒，能保证在预算内吗？</summary>

仅三段等待的计划上限相加就是 750 毫秒，还没算解析、排队、两次尝试间的间隔和返回页面的时间。需要按剩余总时间分配单次预算，并限制次数。若大量请求都在同一时刻重试，可能让原本已经缓慢的依赖更忙。先找出允许重试的操作，再考虑间隔和随机分散。

</details>

[分布式系统的困难](https://aws.amazon.com/builders-library/challenges-with-distributed-systems/)　·　[请求重试与幂等](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)　·　[单调时钟](https://docs.python.org/3/library/time.html#time.monotonic)

## 换个情况，自己判断

服务端已登记借阅，但回执到达前调用端超时。此时页面怎样处理能降低重复扣书的风险？

- **A**　显示必定失败，立即换新申请号再扣一次
- **B**　先标待确认，按原申请号查结果
- **C**　把等待时间增加一倍，以后就不会出现结果不明

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 超时说明调用端没有及时拿到答复。保留同一次操作的身份，服务端才能识别先前的结果。

**如果你选了 A**　换号会使同一意图看起来像两次独立操作，可能多扣一本。

**如果你选了 C**　延长等待可能减少部分超时，仍不能消除答复丢失等情形。

</details>

---

**继续动手**　[把目录和库存拆成两个进程，亲手触发一次熔断](../practice/01-stock/README.md)　·　[独立完成一道变式](../practice/01-stock/README.md#try-b0602)

**原始资料**　[AWS · 1](https://aws.amazon.com/builders-library/challenges-with-distributed-systems/)　·　[AWS · 2](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

[← 微服务架构](microservices.md)　·　[专题目录](README.md)　·　[技术异构性 →](polyglot.md)

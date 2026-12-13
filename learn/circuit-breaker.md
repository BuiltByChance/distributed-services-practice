# 熔断怎样决定下一次请求还要不要发

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stock/README.md)　·　[独立练习](../practice/01-stock/README.md#try-b0604)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[分布式系统](distributed-systems.md)

库房当前没有响应。每个进来的读者都去等一遍，只能得到同样的失败，同时还占着目录服务的处理时间。能不能记住最近几次失败，在依赖很可能仍有问题时，先暂停调用一小段时间？这就是熔断器要解决的事。英文叫 Circuit Breaker，常会读到 Closed、Open 和 Half-Open 三种状态。

## 先跟着纸上的时钟走

本实验故意把规则写得很小。连续失败两次，接下来暂停尝试 3 秒。过了等待时间，放行一次探测，成功就恢复，失败则重新等待。数字只用来演示，正式服务还要结合流量、延迟和问题类型决定。

| 当前时刻 | 请求遇到什么 | 有没有真的调用库房 | 处理后 |
| --- | --- | --- | --- |
| 10 秒 | 第一次超时 | 有 | 连续失败 1 次 |
| 10 秒 | 第二次超时 | 有 | 记下 13 秒前先别尝试 |
| 10 秒 | 第三次立刻到达 | 没有 | 直接返回 open |
| 13.1 秒 | 允许试一次，仍然失败 | 有 | 再等到 16.1 秒 |
| 13.1 秒 | 紧接着又一次请求 | 没有 | open |
| 16.2 秒 | 探测成功，结果为 0 本 | 有 | 清空失败次数，恢复 |

Closed 叫闭合，允许通过。Open 叫开路，暂停通过。Half-Open 叫半开，先让有限的请求试一试。注意“开路”听起来容易被误解成开放请求，本例里它恰好会跳过实际调用。

## 不用真的等待，给程序一只可控制的钟

进入 `practice/01-stock`，运行 `python test_breaker.py`。这个测试不需要启动 Node。打开同目录的 catalog.py，只找 Breaker。`__init__` 负责设置初值。默认 clock 是 time.monotonic 这个函数，括号在之后的 `self.clock()` 才出现。这样测试可以传入另一个决定当前时刻的函数。

在旁边新建 `trace.py`，执行 `python trace.py`。

```python
from catalog import Breaker

now = [10.0]
breaker = Breaker(lambda: now[0])
calls = []

def fail():
    calls.append("调用过")
    raise TimeoutError()

for i in range(3):
    value, state = breaker.read(fail)
    print(i + 1, value, state, len(calls))

now[0] += 3.1
print(breaker.read(lambda: {"left": 0}))
print(breaker.failures)
```

`lambda: now[0]` 表示一个不接收参数、每次被调用时返回列表第一项的匿名函数。修改 now[0] 就能推进测试时钟。`breaker.read(fail)` 传入函数本身，是否真的调用由 read 决定。若写 `fail()`，会在进入 read 之前抛出错误，熔断器就没有机会保护它了。

fail 每次被调用都向列表补一项，再主动抛 TimeoutError。前两轮 state 为 unavailable，calls 长度依次是 1、2。第三轮 state 为 open，长度仍为 2。推进时钟后传入能返回 0 本的函数，得到 fresh，失败次数回到 0。表格上第四行故意让探测失败，这个小脚本改成了第一次探测就成功，配套的 test_breaker.py 验证了另一条分支。

## 再回到网络上验证

按配套实作启动库存和目录。向 8410 的 `/catalog/1?slow=1` 连发两次，然后在 3 秒内请求正常的 `/catalog/1`，状态依次应为 unavailable、unavailable、open。等超过 3 秒再正常请求，会读到 fresh。对比三件不同的事。

- 超时限制一次已发出的等待。
- 熔断根据过去的结果决定本次是否发出去。
- 降级决定事后给读者展示什么内容。

这份程序使用串行 HTTPServer，同一时刻只处理一个目录请求。它在冷却结束后允许下一次实际调用，效果相当于一次探测，没有另写一个名叫 half-open 的状态。并发服务里需限制探测名额和保护共享状态。正常 404 在这里按未命中处理，不应该因为书号不存在就判断整个库房失效。

<details>
<summary>练习　第一次失败后插入一次成功，再失败一次，第四次应该直接拒绝吗？</summary>

不会。成功会将连续失败计数重置。用新的 Breaker 依次执行 `read(fail)`、`read(lambda: {"left": 2})`、`read(fail)`，下一次仍允许尝试。若第四次也是失败，之后在等待期内的第五次才会得到 open。用 calls 的长度验证函数到底调用了几次。

</details>

[断路器的状态与适用范围](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)　·　[Python 异常层次](https://docs.python.org/3/library/exceptions.html#exception-hierarchy)

## 换个情况，自己判断

练习规定连续两次失败后暂停调用 3 秒。第 20 秒出现第二次失败，第 21 秒又来一次查询，熔断器会怎样做？

- **A**　返回暂不可用，跳过本次调用
- **B**　向库存进程连续发送三次请求
- **C**　把上次已知的库存自动改成 0

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 尚在等待窗口内。到第 23 秒之后才有机会让少量请求试探恢复情况。

**如果你选了 B**　3 在这里是等待秒数，和重试次数没有对应关系。

**如果你选了 C**　熔断决定是否允许调用。库存数据如何呈现要由单独的业务规则决定。

</details>

---

**继续动手**　[把目录和库存拆成两个进程，亲手触发一次熔断](../practice/01-stock/README.md)　·　[独立完成一道变式](../practice/01-stock/README.md#try-b0604)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

[← 技术异构性](polyglot.md)　·　[专题目录](README.md)　·　[服务降级 →](degradation.md)

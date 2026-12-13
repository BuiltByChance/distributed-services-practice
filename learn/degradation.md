# 服务降级为什么要区分“库存 0”和“不知道库存”

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stock/README.md)　·　[独立练习](../practice/01-stock/README.md#try-b0605)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

[先猜结果，再一步步核对](walk.md#walk-service)

**需要时回看**　[熔断](circuit-breaker.md)

目录知道书名和作者，库房却暂时没有回应。如果直接把整页变成错误，读者连书名都看不到。如果把库存写成 0，又会让读者以为确实已经借光。**服务降级**是在某些能力暂时不可用时，保留能够可靠提供的部分，并明确告诉使用者少了什么。

## 先观察一次部分成功

在 `practice/01-stock` 两个终端分别启动 `node stock.mjs 8411 A` 和 `python catalog.py`。用浏览器访问 8410 端口的下列路径。将慢请求放在最后，避免前面的熔断实验影响结果。若上次实验刚结束，先等超过 3 秒再访问一次正常地址。

| 路径 | stock | state | canBorrow | 读者应看见 |
| --- | --- | --- | --- | --- |
| /catalog/1 | 2 | fresh | true | 可借 2 本 |
| /catalog/2 | 0 | fresh | false | 当前已借完 |
| /catalog/1?slow=1 | null | unavailable | false | 库存暂时无法确认 |

后两行都禁止立即借阅，原因却完全不同。`null` 表示此处没有返回可用数量，转换到 Python 对应 None。`false` 是这次没有给出允许借阅的判断。读者能看到的消息要结合状态与数量，不能单看按钮能不能按。

## 把读者看到的那句话写成函数

新建 `message.py`，运行 `python message.py`。先用固定数据模拟服务器响应，不需要碰网络。

```python
def message(row):
    if row["state"] == "missing":
        return "暂未找到库存记录"
    if row["state"] != "fresh" or row["stock"] is None:
        return "库存暂时无法确认"
    if row["stock"] == 0:
        return "当前已借完"
    return f"可借 {row['stock']} 本"

for data in [
    {"stock": 2, "state": "fresh"},
    {"stock": 0, "state": "fresh"},
    {"stock": None, "state": "unavailable"},
    {"stock": None, "state": "open"},
    {"stock": None, "state": "missing"},
]:
    print(message(data))
```

先检查记录不存在，再检查信息是否可靠，最后才解释具体数量。`is None` 询问是否为特殊空值，不能用 `if not row["stock"]` 代替，后者会同时接住 0 和 None。f 字符串外用双引号、里面字典键用单引号，让一对引号不会提前结束另一段。第三和第四个输入一条实际等待失败、一条被快速跳过，都没有可信数量，面向读者的文案可以相同。

配套 catalog.py 中 `left is not None and left > 0` 利用短路特性。左侧不成立就不再比较 None 与数字。当前目录接口仍返回 HTTP 200 并在正文标记部分结果，这是本例约定。若一个操作唯一目的就是确认库存，无法完成时可以另行规定失败状态。哪些信息能够继续提供要由业务语义决定。

<details>
<summary>练习　能否把上一次的可借 2 本暂时显示出来？怎样避免误导？</summary>

可以单独显示「上次查询为 2 本」并标上实际观察时间，明确当前位置不是最新确认。不能把历史值写成 fresh，也不能借此保证本次借阅成立。真正提交借阅时应由持有库存的服务再次检查并完成相应写入。若数据过期代价很高，可只显示暂时不可确认。

</details>

[Google SRE 的过载处理与降级](https://sre.google/sre-book/handling-overload/)　·　[Python 空值与真假判断](https://docs.python.org/3/library/stdtypes.html#truth-value-testing)

## 换个情况，自己判断

书名已查到，但库存请求超时，且没有可靠的旧数据。详情页应怎样降级？

- **A**　保留书名，库存显示暂未知
- **B**　直接显示已借完，并记作库存为 0
- **C**　默认显示可以借一本并告知已借成功

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 保留已确定的信息，并把无法取得的部分明确呈现给读者。

**如果你选了 B**　已借完是一个确定的业务结论。查询失败时没有证据支持这个数。

**如果你选了 C**　服务不可用时难以确认库存和扣减结果，不能据此承诺成功。

</details>

---

**继续动手**　[把目录和库存拆成两个进程，亲手触发一次熔断](../practice/01-stock/README.md)　·　[独立完成一道变式](../practice/01-stock/README.md#try-b0605)

**原始资料**　[sre.google](https://sre.google/sre-book/handling-overload/)

[← 熔断](circuit-breaker.md)　·　[专题目录](README.md)　·　[Java 微服务框架 →](java-microservices.md)

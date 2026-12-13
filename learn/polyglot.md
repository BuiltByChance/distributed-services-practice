# 技术异构性，为什么 Python 能读 Node.js 返回的对象

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stock/README.md)　·　[独立练习](../practice/01-stock/README.md#try-b0603)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[Node.js 进程、Map、require 与导出](basics/node-data.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[微服务架构](microservices.md)

库存用 JavaScript，目录用 Python。两边没有互相导入代码，也没有共享变量。能合作的关键在于它们都按同样的约定收发消息。系统允许不同部分用不同技术实现，这叫技术异构性。

## 一份数据有三种表示

在 `practice/01-stock` 运行 `node stock.mjs 8411 A`。下面三段是书号 1 的数据在不同位置的样子，注意引号和类型。

```js
const item = { id: '1', left: 2, source: 'A' };
console.log(JSON.stringify(item));
```

JavaScript 里 item 指向对象。JSON.stringify 将它编码为 JSON 文字。Node.js 版本的库存服务用 HTTP 把下面这样的内容送出去。

```json
{"id":"1","left":2,"source":"A"}
```

在另一个终端新建 `inspect_stock.py`。避开 types.py 这个名字，Python 自己也有一个叫 types 的模块。写入下面程序，运行 `python inspect_stock.py`。

```python
import json
from urllib.request import urlopen

with urlopen("http://127.0.0.1:8411/stock/1", timeout=2) as response:
    item = json.load(response)
    print(response.status, response.headers.get_content_type())

for k in ("id", "left", "source"):
    print(k, repr(item[k]), type(item[k]).__name__)
```

HTTP 状态为 200，类型是 application/json。json.load 得到字典。repr 显示值的 Python 表示，文字会带引号。type 取得类型对象，`.__name__` 读取其名字。三行应分别是 id '1' str、left 2 int、source 'A' str。JSON 里的 true 到 Python 会成为 True，null 会成为 None。两边是在转换数据，Node 里的函数、Map 对象方法等并没有一同传来。

## 试一次看似无害的改名

在自己的 stock.mjs 副本里，只把发送成功结果那一处的 `left:values.get(id)` 改成 `remaining:values.get(id)`。停掉旧库存进程并重启，inspect_stock.py 仍然能收到 200，却会因为找不到 left 而出现 KeyError。再按配套方式请求目录，catalog.py 会检查字段类型，不符合就按依赖异常处理。恢复字段名。

若改成 `left:String(values.get(id))`，字段名仍在，数字却变成文字。比较大小和加减都可能出错。这就是为什么接口约定还要写清字段名、类型、是否可缺、单位和各种错误状态。需要平稳改名时，可以在一段过渡时间同时提供两字段，确认消费者完成切换后再移除旧名，并考虑严格拒绝额外字段的消费者。

<details>
<summary>判断题　库存团队改用 Java，目录也必须一起重写吗？</summary>

只要网络地址能正确定位，新实现保留 HTTP 方法、地址规则、JSON 表示、错误语义和可接受的时间行为，目录可以保持原样。反过来，即使用同一种语言，擅自把 number 改成 string 也会破坏约定。多种技术会增加构建、监控和人员维护成本，是否采用还要看收益。

</details>

[JSON 的数据类型](https://www.rfc-editor.org/rfc/rfc8259.html)　·　[Python JSON 转换表](https://docs.python.org/3/library/json.html#json.JSONDecoder)

## 换个情况，自己判断

Node 以前返回 {"left":2}，现在改成 {"left":"2"}。Python 仍能成功解析 JSON，执行 left + 1 时却失败。最可能漏检了什么？

- **A**　两种语言不能通过 HTTP 传递数字
- **B**　接口约定里 left 的数据类型
- **C**　Python 和 Node 必须使用相同的变量名称

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 第二种写法让解析结果成为字符串。能解出 JSON 只说明格式可读，还需要核对字段含义和类型。

**如果你选了 A**　JSON 明确支持数值。去掉数值外的双引号就可以表达数字 2。

**如果你选了 C**　双方只需对交换的数据和行为达成一致，内部变量可以各取各的名字。

</details>

---

**继续动手**　[把目录和库存拆成两个进程，亲手触发一次熔断](../practice/01-stock/README.md)　·　[独立完成一道变式](../practice/01-stock/README.md#try-b0603)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

[← 分布式系统](distributed-systems.md)　·　[专题目录](README.md)　·　[熔断 →](circuit-breaker.md)

# 微服务从一个查书函数拆成两个独立程序，会多出哪些事

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-stock/README.md)　·　[独立练习](../practice/01-stock/README.md#try-b0601)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Node.js、npm、模块和 import](basics/modules.md)　·　[Node.js 进程、Map、require 与导出](basics/node-data.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)

**需要时回看**　[单体架构](https://github.com/BuiltByChance/backend-engineering-review/blob/main/learn/monolith.md)　·　[HTTP](https://github.com/BuiltByChance/web-protocols-review/blob/main/learn/http.md)

图书目录负责书名，库房负责还有几本。读者访问一次详情页，要同时看到书名和库存。先在一个程序里完成，再把其中一项交给另一个进程。观察同一个数字 2 要经过哪些步骤。

## 一开始只需要两张小表

新建 `local.py`，执行 `python local.py`。

```python
titles = {"1": "Web", "2": "Go"}
stock = {"1": 2, "2": 0}

def view(book_id):
    return {"title": titles[book_id], "stock": stock[book_id]}

print(view("1"))
```

花括号里的键和值用冒号分开。`titles[book_id]` 用文字书号取标题。这里假设书一定存在，访问同一个 Python 程序中的两份数据就能得到标题 Web、库存 2。修改后整体测试并整体发布，对一支小团队可能已经足够。

现在假设库存还被取书机、网站和客服三个程序使用。希望由库房统一决定什么时刻能借，其他程序不能随意改数字。目录页面改版时，库存服务也不应该被迫跟着重新部署。这才有理由考虑把两类职责分开。

## 把库存读取换成一次 HTTP 请求

进入 `practice/01-stock`，终端 A 运行 `node stock.mjs 8411 A`。这里需要 Node.js 24。stock.mjs 是库存程序，8411 是本机端口，A 是给这份运行实例取的标记。打开 `http://127.0.0.1:8411/stock/1`，应得到 `{"id":"1","left":2,"source":"A"}`。

在同一目录用第二个终端新建 `remote.py`，运行 `python remote.py`。

```python
from urllib.request import urlopen
import json

titles = {"1": "Web", "2": "Go"}

def view(book_id):
    address = f"http://127.0.0.1:8411/stock/{book_id}"
    with urlopen(address, timeout=2) as response:
        record = json.load(response)
    return {"title": titles[book_id], "stock": record["left"]}

print(view("1"))
```

f 字符串在花括号位置填入书号。urlopen 发起 GET，请求的另一端是库存进程。timeout 的单位是秒，给底层阻塞操作设置等待限制。with 让响应在离开这段代码时关闭。json.load 读取返回的 JSON 并解析成 Python 字典。库房把数量叫 left，目录把同一个值叫 stock。最终输出与前一个例子相同，走的路却变了。

```text
读者要看书号 1
   ↓
目录程序找到标题 Web
   ↓  GET /stock/1
库存程序查到 left = 2
   ↓  JSON
目录程序把 Web 与 2 组合后返回
```

先在终端 A 按 Ctrl+C，再运行 remote.py。书名仍在本地，整个函数却因请求失败而不能返回。微服务之间容易出现这种局部失败，后续的超时、熔断和降级就是从这里开始。重新运行终端 A 的命令恢复服务。

## 再把目录做成可被别人访问的接口

终端 B 运行配套 `python catalog.py`，访问 `http://127.0.0.1:8410/catalog/1`。目录服务接到请求，再访问库存服务，最后除了标题和库存还会给出 state 与 canBorrow。它有自己的进程、入口和出错策略。可以停止目录而让库存继续工作。

微服务通常围绕可独立演进的业务能力划分，尽量做到可以独立开发、测试和部署。两个进程只是这里的教学手段。真正拆分还要决定由谁拥有数据、怎样保持接口兼容、出了问题怎样追踪、两处修改如何协调。一个程序里也可以先划清模块边界，无须为了每个函数多开一个服务。

<details>
<summary>设计题　书名改错了和最后一本被借走，哪一边应当能单独完成修改？</summary>

书名由目录管理，库存变化由库存服务在真正写入时校验。目录可以根据上一次读数展示提示，但它的可借标记只是一刻的观察。若两个服务都能直接减共享表中的库存、每次改字段都必须同时发布，部署独立性和数据责任都会变差。先把职责与接口说清，再评估拆分是否值得。

</details>

[微服务特征与权衡](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)　·　[Python urlopen](https://docs.python.org/3/library/urllib.request.html#urllib.request.urlopen)

## 换个情况，自己判断

原来查库存只是调用一个本地函数。把它独立成另一个可部署的服务后，即使计算公式不变，也新增了哪种情况？

- **A**　目录仍在运行，但库存服务可能暂时联系不上
- **B**　拆开后每次读库存一定比原来的函数调用快
- **C**　两个程序都在一台电脑上就仍然直接共享变量

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 单独部署带来了独立变化的机会，也引入了跨进程通信。调用方需要考虑等待多久、失败时怎样答复。

**如果你选了 B**　独立伸缩可能改善系统容量。单次请求还可能多出消息传递和排队时间。

**如果你选了 C**　两个进程通常拥有各自的内存空间。同机并不会让普通变量自动共享。

</details>

---

**继续动手**　[把目录和库存拆成两个进程，亲手触发一次熔断](../practice/01-stock/README.md)　·　[独立完成一道变式](../practice/01-stock/README.md#try-b0601)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

[专题目录](README.md)　·　[分布式系统 →](distributed-systems.md)

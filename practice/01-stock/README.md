# 01　把目录和库存拆成两个进程，亲手触发一次熔断

[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-client/README.md)

**验收目标**　从一次调用失败区分超时、熔断和业务降级，明确真正的零库存与未知库存。

**实测**　Node.js 24 和 Python 3.13。本机 HTTP 制造延时、跳过故障调用、冷却后恢复；独立时钟测试失败探测

<a id="learn-b0601"></a><a id="learn-b0602"></a><a id="learn-b0603"></a>

<details>
<summary>先修回顾与原始资料 · 微服务架构 / 分布式系统 / 技术异构性</summary>

**微服务架构（Microservices）**　围绕业务能力拆分能独立开发和部署的服务。各服务管理自己的数据和内部实现，借助明确的接口或事件对外协作。

[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

**分布式系统（Distributed Systems）**　多个节点通过消息协作，节点与网络可能独立发生故障。调用方在期限内没有收到响应，只能确定自己没拿到结果。

[AWS · 1](https://aws.amazon.com/builders-library/challenges-with-distributed-systems/)　·　[AWS · 2](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/)

**技术异构性（Polyglot Programming）**　不同服务可根据负载、工具和团队经验选择语言、框架与数据存储。稳定的外部契约允许实现细节各自变化。

[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices)

</details>

目录负责书名，库存负责数量。二者通过小型 JSON 契约协作，可以独立启动和失败。本例用 Python 查询 Node 服务，演示技术异构下仍要约定 id 类型、字段、错误含义和时间预算。独立进程带来部署自由，也引入了网络失败、版本兼容和数据一致性问题。如果改动总要同步发布，或一次请求必须穿过过多服务，拆分边界值得重新审视。

在两个终端中进入本章。终端 A 运行 `node stock.mjs 8411 A`。终端 B 先运行 `python test_breaker.py`，再运行 `python catalog.py`。请求只发到本机固定端口。

**[stock.mjs](stock.mjs)**

```js
import {createServer} from 'node:http';
const port=Number(process.argv[2]||8411);
const source=process.argv[3]||'A';
const values=new Map([['1',2],['2',0]]);
createServer((req,res)=>{
  const {pathname}=new URL(req.url,'http://local');
  const m=/^\/(stock|slow)\/(\d+)$/.exec(pathname);
  const id=m?.[2];
  const ok=req.method==='GET'&&values.has(id);
  function send(){
    res.writeHead(ok?200:404,{'Content-Type':'application/json','X-Replica':source});
    res.end(JSON.stringify(ok?{id,left:values.get(id),source}:{error:'missing'}));
  }
  if(m?.[1]==='slow')setTimeout(send,550);
  else send();
}).listen(port,'127.0.0.1',()=>console.log(source+' ready '+port));
```

```sh
curl http://127.0.0.1:8411/stock/1
curl http://127.0.0.1:8410/catalog/1
curl http://127.0.0.1:8410/catalog/2
```

直接读取的字段有 id、left、source。聚合接口额外包含标题和 canBorrow。第 2 本为 stock 0，状态 fresh，能确定当前不可借。服务 A 的 slow 路由仅用于本机演示延时。

## 看失败如何改变下一次请求

<a id="learn-b0604"></a><a id="learn-b0605"></a>

<details>
<summary>先修回顾与原始资料 · 熔断 / 服务降级</summary>

**熔断（Circuit Breaker）**　关闭时放行远程调用。失败达到阈值后打开，快速拒绝一段时间。随后进入半开状态，放行少量探测请求，再据结果恢复或重新打开。

[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker)

**服务降级（Graceful Degradation）**　资源紧张或依赖不可用时，减少返回的数据、改用成本更低的计算，或暂时关闭次要功能，优先维持核心流程。

[sre.google](https://sre.google/sre-book/handling-overload/)

</details>

**[catalog.py](catalog.py)**

```python
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.request import urlopen
from urllib.error import HTTPError
from urllib.parse import urlsplit, parse_qs

class Breaker:
    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.failures = 0
        self.until = None

    def read(self, fetch):
        if self.until is not None and self.clock() < self.until:
            return None, "open"
        try:
            value = fetch()
        except (OSError, ValueError):
            self.failures += 1
            if self.failures >= 2:
                self.until = self.clock() + 3
            return None, "unavailable"
        self.failures = 0
        self.until = None
        return value, "fresh"

breaker = Breaker()

def lookup(mode, book):
    try:
        with urlopen(f"http://127.0.0.1:8411/{mode}/{book}",timeout=.18) as r:
            payload = json.load(r)
    except HTTPError as exc:
        if exc.code == 404:
            return {"missing": True}
        raise
    if not isinstance(payload, dict) or type(payload.get("left")) is not int:
        raise ValueError("bad stock response")
    return payload

class Catalog(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path)
        book = parts.path.removeprefix("/catalog/")
        if not parts.path.startswith("/catalog/") or book not in ("1", "2"):
            self.send_error(404)
            return
        mode = "slow" if parse_qs(parts.query).get("slow") == ["1"] else "stock"
        stock, state = breaker.read(lambda: lookup(mode, book))
        left = stock.get("left") if stock else None
        body = json.dumps({"id": book, "title": "Web" if book=="1" else "Go",
                           "stock": left, "state": "missing" if stock and stock.get("missing") else state,
                           "canBorrow": left is not None and left > 0}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    HTTPServer(("127.0.0.1",8410),Catalog).serve_forever()
```

连续执行下面几条请求，前两次故意让 550 毫秒的上游超过本地 180 毫秒的等待设置。第三次要紧接在第二次后面。

```sh
curl "http://127.0.0.1:8410/catalog/1?slow=1"
curl "http://127.0.0.1:8410/catalog/1?slow=1"
curl http://127.0.0.1:8410/catalog/1
```

| 观察 | 库存字段 | 发生了什么 |
| --- | --- | --- |
| 第一次和第二次慢请求 | null，unavailable | 等待失败，累计到两次后开路 |
| 开路后立刻访问正常地址 | null，open | 在本机直接短路，上游没有收到新请求 |
| 等超过 3 秒再请求正常地址 | 2，fresh | 允许探测，成功后故障计数清零 |

超时限制一次等待。熔断根据一段失败历史决定接下来是否允许调用。降级规定拿不到库存时仍返回什么。目录仍可阅读，但未知库存绝不能显示成已售罄或确认可借。这个读接口用 200 加显式状态表达部分结果，真实写入口仍然应到权威库存服务完成原子校验。超时也无法证明上游没有执行。

**[test_breaker.py](test_breaker.py)**

```python
from catalog import Breaker

clock = [10.0]
b = Breaker(lambda: clock[0])
calls = []

def timeout():
    calls.append("upstream")
    raise TimeoutError()

assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "open")
assert len(calls) == 2
clock[0] += 3.1
assert b.read(timeout) == (None, "unavailable")
assert b.read(timeout) == (None, "open")
clock[0] += 3.1
assert b.read(lambda: {"left": 0}) == ({"left": 0}, "fresh")
assert b.failures == 0
print("closed -> open -> probe failed -> open -> recovered")
```

## 查看简化假设

这里使用串行 HTTPServer，一次只会有一个恢复探测，单个断路器代表同一依赖。切换到并发运行时需要线程安全、探测名额与合理统计窗口。计时使用单调时钟，测试通过可控制的 clock 推进时间。urllib 的 timeout 作用于底层阻塞操作，不能直接当成整个请求路径的硬截止。真实系统应分配总时间预算并限制重试。本例将正常的 404 作为业务未命中处理。

## 动手改

在独立测试中插入一次「失败 → 成功 → 失败」。若规则是连续失败两次才熔断，接下来会不会立即短路？

<details>
<summary>判断</summary>

不会。成功应清掉历史连续失败。再次用计数列表验证下一次确实调用了上游。将 0、未知和未找到作为三种不同输入分别断言。最后停掉终端 A，请求 B 并核对目录仍能读，恢复 A 后等到下一次允许探测再检查。

</details>

[微服务边界](https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/microservices) · [断路器模式](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) · [过载下的降级](https://sre.google/sre-book/handling-overload/) · [Python URL 请求](https://docs.python.org/3/library/urllib.request.html)

---

[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-client/README.md)

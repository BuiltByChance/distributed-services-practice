# 负载均衡把 12 次查询分给 A、B，怎样知道它真的生效

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-nginx/README.md)　·　[独立练习](../practice/05-nginx/README.md#try-c0104)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)　·　[配置文件、缩进、环境变量与占位符](basics/config.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[打开终端、进入目录、读命令、停止服务](basics/terminal.md)

**需要时回看**　[反向代理](reverse-proxy.md)　·　[服务发现](service-discovery.md)

库存服务有两份，读者只访问一个网址。要把请求分给不同实例，就需要一个选择目标的办法，这叫负载均衡。**轮询**是按一定顺序轮流选。**权重**则表达长时间里希望各实例分到请求的相对比例。先测再改，避免只靠页面上的库存数字猜测。

## 为什么看库存没有用

A 和 B 的 1 号书都有 2 本。哪怕所有请求只到了 A，页面仍然显示 2。配套 stock.mjs 在正文 source 和响应头 X-Replica 里写入不同实例名，NGINX 则记录实际目标端口。三处对照能看出谁处理了查询。

按 `practice/05-nginx` 的说明启动两个库存和 8416 入口。新建 `count_targets.py`，在同一台电脑运行 `python count_targets.py`。

```python
from urllib.request import urlopen
from collections import Counter
import json

seen = []
for i in range(12):
    with urlopen("http://127.0.0.1:8416/api/stock/1", timeout=4) as reply:
        data = json.load(reply)
        name = data["source"]
        assert name == reply.headers["X-Replica"]
        seen.append(name)

print(" ".join(seen))
print(Counter(seen))
```

seen 是逐次追加的列表。range(12) 让循环运行十二次。assert 比较正文和头中的来源，若两个不同就中止。join 用空格把一组文字连接起来。Counter 将相同值出现的次数加起来。配套配置用一个工作进程，两台健康且等权时，当前这组串行请求通常会得到 A、B 各 6 次，谁先出现并不重要。

## 改成 2 比 1

在个人副本的 nginx.conf 里，只修改 upstream inventory 内 A 那一行。保持 B 不变。检查配置并按 NGINX 一篇的操作重载自己的练习实例，或正常停止后重新启动。

```nginx
server 127.0.0.1:8411 weight=2 max_fails=1 fail_timeout=5s;
```

如果默认的 B 权重为 1，总权重就是 3。A 的目标份额是 2/3，12 次乘 2/3 得到 8。B 约为 4。再次运行脚本并记录实际结果。若只有两个请求，恰好都发给不同节点也无法否定 2 比 1。多工作进程、同时进行的请求、节点失败和其他流量都可能影响某组观测。

## 再尝试一次局部故障

停止本机 B，A 保持运行，再查几次。配套的 NGINX 设置允许在符合条件的连接错误或超时出现时尝试另一台。查看 logs/access.log，某一条请求可能记录两个上游地址。最终返回 200 不代表第一次尝试一定成功。恢复 B，等过本例 5 秒的失败窗口再请求。测试完恢复 A 原来的权重。

同样多的请求不一定消耗同样多的算力。一次大报表和一次查书号代价可能不同。还有按活动连接数等策略。选择策略前先问希望改善的是请求数分配、排队时间还是资源利用率。这里两份内存库存只用于读演示，各自独立的写入不会自动同步。

<details>
<summary>思考　A 刚借光最后一本，B 显示还剩 1。再调权重能保证不超借吗？</summary>

不能。权重选择这次把请求送到哪一份，无法把两份独立账本变成同一份。实际库存要有权威写入点和并发校验。负载均衡、服务发现、共享状态和失败重试需要分别设计与验证。

</details>

[NGINX 的轮询、权重和其他方法](https://nginx.org/en/docs/http/load_balancing.html)　·　[upstream 参数](https://nginx.org/en/docs/http/ngx_http_upstream_module.html#server)

## 换个情况，自己判断

给 A、B 配了 3 比 1 的权重。两者稳定可用，怎样验证长期流量分配是否符合预期？

- **A**　按来源统计大量请求的比例和失败数
- **B**　只要第一个响应来自 B 就断定配置出错
- **C**　只看所有请求平均耗时，不记录实例标记

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 权重表达相对份额。结合样本量、重试和失败情况才知道流量实际落到了哪里。

**如果你选了 B**　权重较小的 B 仍然可以获得请求。单一样本无法反映长期比例。

**如果你选了 C**　平均耗时可能相近，仍然不知道每个实例实际分到了几次。

</details>

---

**继续动手**　[NGINX 同时提供静态首页和双副本反向代理](../practice/05-nginx/README.md)　·　[独立完成一道变式](../practice/05-nginx/README.md#try-c0104)

**原始资料**　[nginx.org](https://nginx.org/en/docs/http/load_balancing.html)

[← 反向代理](reverse-proxy.md)　·　[专题目录](README.md)　·　[NGINX →](nginx.md)
